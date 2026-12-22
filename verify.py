"""Offline checks. Run with the standard library or install verify-requirements.txt first."""

import argparse
import ast
import importlib.util
import os
import re
import sys
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def structure():
    projects = sorted(p for p in EXAMPLES.iterdir() if (p / "main.py").exists())
    check(len(projects) == 45, "Review domestic service coverage for new examples")
    index = (ROOT / "README.md").read_text("utf-8")
    report = (ROOT / "ACCEPTANCE.md").read_text("utf-8")
    for page in [*ROOT.glob("*.md"), *EXAMPLES.glob("*/README.md")]:
        body = page.read_text("utf-8")
        for href in re.findall(r"\]\(([^)]+)\)", body):
            if not href.startswith("https://"):
                check((page.parent / href).is_file(), f"Broken link in {page}: {href}")
    for path in projects:
        for file in (
            "README.md",
            ".env.example",
            "runtime.py",
            "requirements.txt",
            ".gitignore",
        ):
            check((path / file).is_file(), f"{path.name} lacks {file}")
        check(
            f"cd examples/{path.name}" in (path / "README.md").read_text("utf-8"),
            "Wrong project path",
        )
        for file in path.iterdir():
            if (
                file.name
                not in {"Dockerfile", "requirements.txt", ".env.example", "publish.yml"}
                and file.suffix != ".py"
            ):
                continue
            content = file.read_text("utf-8")
            for old in (
                "MODEL_URL",
                "MODEL_API_KEY",
                "CODEX_API_KEY",
                "ANTHROPIC_API_KEY",
                "ghcr.io",
                "github.com",
                "api.openai.com",
                "api.anthropic.com",
                "docker.io",
                "pypi.org",
            ):
                check(old not in content, f"Review dependency in {file}")
        check(
            "mirrors.aliyun.com/pypi/simple/"
            in (path / "requirements.txt").read_text("utf-8"),
            "Dependency mirror",
        )
        link = f"examples/{path.name}/README.md"
        check(link in index and link in report, f"Missing project link: {link}")
        body = (path / "README.md").read_text("utf-8")
        for step in (
            "第一步",
            "第二步",
            "第三步",
            "第四步",
            "第五步",
            "--preflight",
            "--run",
        ):
            check(step in body, f"Missing {step} in {path}")
        check(
            (path / "runtime.py").read_bytes()
            == (projects[0] / "runtime.py").read_bytes(),
            f"Runtime drift: {path}",
        )
        for script in path.glob("*.py"):
            tree = ast.parse(script.read_text("utf-8"), filename=str(script))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    check(not node.level, "Relative import in extracted example")
        for line in (path / ".env.example").read_text("utf-8").splitlines():
            name, _, value = line.partition("=")
            if re.search("KEY|SECRET|PASSWORD|TOKEN", name):
                check(not value, "Example credentials must remain empty")
    print("Structure OK:", len(projects))
    return projects


def bailian_checks(recipe, name, runtime, config):
    """Exercise request routing without credentials or network traffic."""
    cfg = {**config, "DASHSCOPE_API_KEY": "offline-credential", "USE_MODEL": "1"}
    for field in ("OPENCLAW_TEMPLATE", "CODEX_TEMPLATE", "CLAUDE_TEMPLATE"):
        cfg[field] = "fixture"
    for bad in (
        {"BAILIAN_WORKSPACE_ID": "domain.invalid"},
        {"BAILIAN_MODEL": "foreign-model"},
    ):
        try:
            recipe.validate_bailian({**cfg, **bad})
        except runtime.Invalid:
            continue
        raise AssertionError(f"Unexpected route in {name}")
    for workspace, host in (
        ("", "dashscope.aliyuncs.com"),
        ("llm-demo", "llm-demo.cn-beijing.maas.aliyuncs.com"),
    ):
        cfg["BAILIAN_WORKSPACE_ID"] = workspace
        recipe.validate_bailian(cfg)
        check(recipe.bailian_host(cfg) == host, "Wrong Bailian endpoint")
        if hasattr(recipe, "chat"):
            with patch.object(recipe.httpx, "post") as post:
                recipe.chat(cfg, [{"role": "user", "content": "offline"}])
                check(
                    post.call_args.args[0]
                    == f"https://{host}/compatible-mode/v1/chat/completions",
                    "Chat URL",
                )
                request = post.call_args.kwargs
                check(request["json"]["model"] == "qwen3.6-flash", "Unexpected model")
                check(
                    request["headers"]["Authorization"] == "Bearer offline-credential",
                    "Missing auth",
                )
                check(not request["follow_redirects"], "No redirects")
        else:
            with patch.object(recipe, "instance") as manager:
                box = manager.return_value.__enter__.return_value
                box.files.read.return_value = "COOKBOOK_OK"
                box.commands.run.return_value.stdout = "COOKBOOK_OK"
                recipe.run(cfg)
                check(
                    manager.call_args.kwargs["allowed_host"] == host,
                    "Wrong egress host",
                )
                call = box.commands.run.call_args
                env = call.kwargs["envs"]
                check(
                    cfg["DASHSCOPE_API_KEY"] not in call.args[0],
                    "Credential in command",
                )
                if name == "claude":
                    check(
                        env["ANTHROPIC_BASE_URL"] == f"https://{host}/apps/anthropic",
                        "Messages URL",
                    )
                    check(
                        env["ANTHROPIC_AUTH_TOKEN"] == cfg["DASHSCOPE_API_KEY"],
                        "Claude auth",
                    )
                else:
                    body = box.files.write.call_args.args[1]
                    check(f"https://{host}/compatible-mode/v1" in body, "CLI URL")
                    check(cfg["DASHSCOPE_API_KEY"] not in body, "Credential persisted")
                    check(
                        env["DASHSCOPE_API_KEY"] == cfg["DASHSCOPE_API_KEY"], "CLI auth"
                    )
                    if name == "codex":
                        import tomllib

                        provider = tomllib.loads(body)["model_providers"]["bailian"]
                        check(provider["wire_api"] == "responses", "Codex transport")
                    else:
                        import json

                        provider = json.loads(body)["models"]["providers"]["bailian"]
                        check(
                            provider["api"] == "openai-completions",
                            "OpenClaw transport",
                        )


def integration(projects):
    import yaml

    flow = yaml.safe_load((EXAMPLES / "flow/publish.yml").read_text("utf-8"))
    check(flow["sources"]["cookbook"]["type"] == "codeup", "Expected Codeup")
    step = flow["stages"]["release"]["jobs"]["build"]["steps"]["publish"]
    check(
        step["step"] == "Command" and "docker push" in step["with"]["run"],
        "Missing publish step",
    )
    model_count = 0
    sys.path.insert(0, str(projects[0]))
    import runtime

    config = {"SANDBOX_REGION": "cn-hangzhou", "E2B_API_KEY": "offline"}
    for override in (
        {"SANDBOX_REGION": "us-west-1"},
        {"SANDBOX_REGION": "cn-hongkong"},
        {"E2B_DOMAIN": "other.invalid"},
        {"E2B_API_URL": "http://localhost"},
        {"E2B_SANDBOX_URL": "http://localhost"},
        {"E2B_DEBUG": "true"},
    ):
        try:
            runtime.connection({**config, **override})
        except runtime.Invalid:
            continue
        raise AssertionError("Accepted an unsafe endpoint")
    with (
        patch.dict(os.environ, {}, clear=True),
        patch.object(Path, "is_file", return_value=True),
    ):
        with patch.object(runtime, "dotenv_values", return_value={"FIELD": "global"}):
            check(runtime.load()["FIELD"] == "global", "Shared config")
        with patch.object(
            runtime,
            "dotenv_values",
            side_effect=[{"FIELD": "global"}, {"FIELD": "local"}],
        ):
            check(runtime.load()["FIELD"] == "local", "Local override")
        with (
            patch.dict(os.environ, FIELD="process"),
            patch.object(runtime, "dotenv_values", return_value={"FIELD": "file"}),
        ):
            check(runtime.load()["FIELD"] == "process", "Process override")
    sdk = Mock()
    sdk.create.return_value.sandbox_id = "offline"
    try:
        with runtime.instance(config, "fixture", 30, sdk):
            raise LookupError("test")
    except LookupError:
        pass
    sdk.create.return_value.kill.assert_called_once_with()
    check(sdk.create.call_args.kwargs["retries"] == 0, "Unexpected create retries")
    for path in projects:
        runtime.HERE = path
        recipe = module(path / "main.py")
        recipe.check()
        if hasattr(recipe, "validate_bailian"):
            bailian_checks(recipe, path.name, runtime, config)
            model_count += 1
        if hasattr(recipe, "check_image"):
            try:
                recipe.check_image(config, "registry.invalid/demo/app:v1")
            except runtime.Invalid:
                pass
            else:
                raise AssertionError("Accepted non-ACR host")
        with patch.dict(os.environ, {}, clear=True):
            try:
                recipe.validate({})
            except runtime.Invalid:
                pass
            else:
                raise AssertionError(f"Missing credentials allowed by {path.name}")
        if hasattr(recipe, "request_code"):
            payload = "print(42)"
            call = {"function": {"name": "plot", "arguments": '{"code":"print(42)"}'}}
            with patch.object(
                recipe,
                "chat",
                return_value={
                    "tool_calls": [call],
                    "content": "\x60\x60\x60python\nprint(42)\x60\x60\x60",
                },
            ):
                code = recipe.request_code(
                    {"BAILIAN_PLANNER_MODEL": "qwen3.6-flash"}, recipe.TASK
                )
                check(code == payload, "Model response parsing failed")
        if path.name in {"batch", "ledger"}:
            results = iter(["50", "50", "25"] if path.name == "batch" else ["70"])

            def remote(box, code, results=results):
                compile(code, "remote", "exec")
                return next(results)

            with (
                patch.object(recipe, "instance"),
                patch.object(recipe, "execute", remote),
            ):
                recipe.run({})
    check(model_count == 15, "Review model coverage")
    print("SDK imports, configuration, cleanup and protocol checks OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    projects = structure()
    if args.full:
        integration(projects)
