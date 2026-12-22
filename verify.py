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
GITHUB_PROJECTS = {"ghcr", "actions"}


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
    tutorials = (ROOT / "TUTORIALS.md").read_text("utf-8")
    check("(TUTORIALS.md)" in index, "Missing tutorial index link")
    rows = [
        line
        for line in index.splitlines()
        if line.startswith("| [") and "](examples/" in line
    ]
    check(len(rows) == len(projects), "Expected one map row per project")
    for row in rows:
        fields = row.strip("|").split("|")
        check(
            len(fields) == 3 and all(field.strip() for field in fields),
            f"Incomplete map row: {row}",
        )
    tutorial_urls = set()
    tutorial_ids = set(re.findall(r"\(examples/([^/]+)/README.md\)", tutorials))
    check(len(tutorial_ids) == 14, "Expected fourteen tutorial projects")
    for line in tutorials.splitlines():
        if not line.startswith("| ["):
            continue
        source = re.search(
            r"\((https://help.aliyun.com/zh/agent-sandbox/[^)]+)\)", line
        )
        check(source, "Missing official tutorial URL")
        tutorial_urls.add(source[1])
        for example in re.findall(r"\(examples/([^/]+)/README.md\)", line):
            check(
                source[1] in (EXAMPLES / example / "README.md").read_text(),
                "Wrong tutorial URL: " + example,
            )
    check(len(tutorial_urls) == 13, "Expected thirteen official tutorials")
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
            if path.name not in GITHUB_PROJECTS | {"swe", "claude"}:
                check(
                    "ghcr.io" not in content and "github.com" not in content,
                    f"Unexpected GitHub dependency in {file}",
                )
            for old in (
                "MODEL_URL",
                "MODEL_API_KEY",
                "CODEX_API_KEY",
                "ANTHROPIC_API_KEY",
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
        check(
            sum(f"]({link})" in row for row in rows) == 1 and link in report,
            f"Missing project link: {link}",
        )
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
        reference = "ghcr" if path.name in GITHUB_PROJECTS else "lifecycle"
        check(
            (path / "runtime.py").read_bytes()
            == (EXAMPLES / reference / "runtime.py").read_bytes(),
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
        if name in {"claude", "skill"}:
            auth = recipe.provider(cfg)
            check(
                auth["ANTHROPIC_BASE_URL"] == f"https://{host}/apps/anthropic"
                and auth["ANTHROPIC_AUTH_TOKEN"] == cfg["DASHSCOPE_API_KEY"],
                "Claude transport",
            )
        elif name == "openclaw":
            with patch.object(recipe, "instance") as manager:
                manager.return_value.__enter__.side_effect = StopIteration
                try:
                    recipe.run(cfg)
                except StopIteration:
                    pass
                check(
                    manager.call_args.kwargs["envs"]["ANTHROPIC_BASE_URL"]
                    == f"https://{host}/apps/anthropic",
                    "OpenClaw transport",
                )
        elif name == "swe":
            check(recipe.model_id(cfg).startswith("qwen"), "SWE model")
        elif hasattr(recipe, "chat"):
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
                import tomllib

                body = box.files.write.call_args.args[1]
                check(f"https://{host}/compatible-mode/v1" in body, "CLI URL")
                check(
                    cfg["DASHSCOPE_API_KEY"] not in body
                    and env["DASHSCOPE_API_KEY"] == cfg["DASHSCOPE_API_KEY"],
                    "CLI credential",
                )
                provider = tomllib.loads(body)["model_providers"]["bailian"]
                check(provider["wire_api"] == "responses", "Codex transport")


def market_checks(runtime, config, name):
    builder = module(runtime.HERE / "build.py")
    builder.check()
    cfg = dict(
        config,
        SANDBOX_TEAM_ID="test",
        ALIBABA_CLOUD_ACCESS_KEY_ID="fixture",
        ALIBABA_CLOUD_ACCESS_KEY_SECRET="fixture",
    )
    builder.validate(cfg)
    named = {**cfg, builder.NAME: "cookbook-demo"}
    req = builder.build_request(named)
    spec = req.body.runtime_config
    expected = {
        "claude": (
            "CLAUDE_TEMPLATE=",
            "claude-code:v0.1.6",
            2,
            2048,
            15360,
            "linux-amd64",
        ),
        "openclaw": (
            "OPENCLAW_TEMPLATE=",
            "openclaw:v0.1.5",
            2,
            4096,
            15360,
            "linux-amd64",
        ),
        "windows-screen": (
            "WINDOWS_TEMPLATE=",
            "fc-e2b-windows:winserver2025-spike-master-alignment-20260923-f87c466957e4d6c12688a29d",
            16,
            16384,
            61440,
            "windows-osworld",
        ),
    }
    target = expected[
        {"skill": "claude", "windows-notepad": "windows-screen"}.get(name, name)
    ]
    check(
        (
            builder.SETTING,
            spec.sandbox_config.image.rsplit("/", 1)[1],
            spec.cpu,
            spec.memory_size,
            spec.disk_size,
            spec.sandbox_config.os_type,
        )
        == target,
        "Unexpected template spec",
    )
    guide = (runtime.HERE / "README.md").read_text()
    if name == "windows-notepad":
        check(
            "使用此模板" in guide and "python build.py" not in guide,
            "Expected marketplace steps",
        )
    else:
        check(builder.HANGZHOU_IMAGE in guide, "Image missing from guide")
        check(
            "python build.py --run" in guide and "使用此模板" not in guide,
            "Expected SDK steps",
        )
    check(builder.SETTING in guide, "Missing template ID setting")
    for invalid in (
        dict(named, SANDBOX_REGION="cn-shanghai"),
        {**named, builder.IMAGE: "registry.invalid/image:v1"},
    ):
        try:
            builder.validate(invalid)
        except runtime.Invalid:
            continue
        raise AssertionError("Accepted unverified image")
    with patch.object(builder, "client") as client:
        api = client.return_value
        empty = Mock(templates=[], next_token=None)
        api.list_templates.return_value.body = empty
        try:
            builder.run(cfg)
        except runtime.Invalid:
            pass
        else:
            raise AssertionError("Missing name must not create a template")
        api.create_template.assert_not_called()
        api.create_template.return_value.body.template_id = "new"
        api.get_template.return_value.body.status.state = "ready"
        builder.run(named)
        api.create_template.assert_called_once()
        existing = Mock(runtime_config=spec, template_id="existing")
        existing.name = named[builder.NAME]
        existing.status.state = "ready"
        api.list_templates.side_effect = [
            Mock(body=Mock(templates=[], next_token="second")),
            Mock(body=Mock(templates=[existing], next_token=None)),
        ]
        builder.run(cfg)
        api.create_template.assert_called_once()
        api.list_templates.side_effect = None
        existing.status.state = "building"
        api.list_templates.return_value.body = Mock(
            templates=[existing], next_token=None
        )
        try:
            builder.run(named)
        except runtime.Invalid:
            pass
        else:
            raise AssertionError("Existing name not protected")
        api.create_template.assert_called_once()


def tutorial_checks(name, recipe, runtime, config):
    if name in {"claude", "openclaw", "skill", "windows-screen", "windows-notepad"}:
        market_checks(runtime, config, name)
    if name == "metrics":
        plans = recipe.queries(
            {
                "SANDBOX_TEAM_ID": "demo",
                "TEMPLATE_ID": "app",
                "SANDBOX_ID": "test",
                "SNAPSHOT_ID": "snapshot",
            }
        )
        check(
            len(plans) == 13 and plans["count"].group_by == ["templateID", "state"],
            "Metric groups",
        )
        check(
            plans["instance"].sandbox_id == "test" and plans["account"].team_id is None,
            "Metric scope",
        )
        check(
            plans["hour"].granularity == "Hour"
            and plans["qos"].granularity == "Day"
            and plans["snapshot"].snapshot_id == "snapshot",
            "Usage dimensions",
        )
        from datetime import datetime

        for key, request in plans.items():
            payload = request.to_map()
            if key in ("account", "count"):
                check(
                    "startTime" not in payload and "endTime" not in payload,
                    "Instant values",
                )
                continue
            minutes = (
                datetime.fromisoformat(payload["endTime"])
                - datetime.fromisoformat(payload["startTime"])
            ).total_seconds() / 60
            expected = (
                30
                if "metricNames" in payload
                else {"hour": 120, "qos": 2880}.get(key, 1440)
            )
            check(minutes == expected, "Time range for " + key)
    elif name == "actions":
        try:
            recipe.verify({"region": "invalid"}, "cn-hongkong")
        except runtime.Invalid:
            pass
        else:
            raise AssertionError("Accepted another region's landing result")
    elif name == "browser":
        desktop = dict(config, BROWSER_TEMPLATE="desktop", DESKTOP_CHROME="1")
        recipe.validate(desktop)
        box = Mock()
        path = "/devtools/browser/12345678-1234-1234-1234-123456789012"
        box.commands.run.return_value.stdout = (
            '{"webSocketDebuggerUrl":"ws://127.0.0.1:9222' + path + '"}'
        )
        check(recipe.desktop_path(box) == path, "Desktop CDP discovery")
        box.files.write.assert_called_once()
        recipe.validate(
            dict(config, BROWSER_TEMPLATE="browser", CDP_PORT="3000", CDP_PATH="/")
        )
    elif name == "claude":

        def invoke(command, **kwargs):
            if command == "claude mcp list":
                return Mock(stdout="fs: filesystem - Connected")
            if "--output-format json" in command:
                return Mock(stdout='notice\n{"result":"ok","session_id":"session-a"}')
            if "--output-format stream-json" in command:
                event = '{"type":"result","is_error":false}\n'
                kwargs["on_stdout"](event[:10])
                kwargs["on_stdout"](event[10:])
                return Mock(stdout=event)
            if "/echo-marker" in command:
                return Mock(stdout="CLAUDE_FILE_LOADED")
            return Mock(stdout="ok")

        with (
            patch.object(recipe, "instance") as session,
            patch.object(recipe, "artifact") as artifact,
        ):
            box = session.return_value.__enter__.return_value
            box.commands.run.side_effect = invoke
            recipe.run(
                dict(
                    config,
                    CLAUDE_TEMPLATE="fixture",
                    GITHUB_REPOSITORY="example/demo",
                    GITHUB_SUBDIR="helloserver",
                    GITHUB_TOKEN="read-only",
                    DASHSCOPE_API_KEY="offline",
                    HTTP_MCP_HOST="example.aliyuncs.com",
                )
            )
            check(box.git.clone.call_args.kwargs["depth"] == 1, "Shallow clone")
            calls = [call.args[0] for call in box.commands.run.call_args_list]
            for part in (
                "git sparse-checkout set --cone -- helloserver",
                "git diff HEAD",
                "--resume session-a",
                "server-filesystem@1.0.0",
                "--transport stdio",
                "--transport http",
                "/summarize-changes",
                "/api-conventions",
            ):
                check(any(part in cmd for cmd in calls), "Missing Claude stage " + part)
            check(
                all("read-only" not in cmd for cmd in calls), "Token exposed to Agent"
            )
            artifact.assert_called_once_with("changes.patch", b"ok")
    elif name == "openclaw":

        def dispatch(cmd, **opts):
            if "config get gateway.controlUi" in cmd:
                return Mock(stdout='{"allowedOrigins":["https://example.invalid"]}')
            if "ss -ltn" in cmd:
                return Mock(stdout="free" if "echo free" in cmd else "ready")
            if "skills list" in cmd:
                return Mock(stdout="summarize-changes echo-marker")
            if "/echo-marker" in cmd:
                return Mock(stdout="OPENCLAW_FILE_LOADED")
            return Mock(stdout="4", pid=12)

        with patch.object(recipe, "instance") as session:
            box = session.return_value.__enter__.return_value
            box.get_host.return_value = "example.invalid"
            box.commands.run.side_effect = dispatch
            recipe.run(
                dict(config, OPENCLAW_TEMPLATE="fixture", DASHSCOPE_API_KEY="offline")
            )
            calls = [c.args[0] for c in box.commands.run.call_args_list]
            check(
                sum("exec openclaw gateway" in c for c in calls) == 2
                and box.commands.kill.call_count == 2,
                "Gateway restart",
            )
            check(
                "onboard" in calls[0]
                and "--custom-compatibility anthropic" in calls[0]
                and "--gateway-token" in calls[0]
                and all("--local" not in cmd for cmd in calls),
                "Provider setup",
            )
            check(len(box.files.write_files.call_args.args[0]) == 2, "Multi-file skill")
    elif name == "traffic":
        for first in (100, 70, 30):
            plan = recipe.routes(first, 100 - first)["http"]
            weights = plan["services"]["split"]["weighted"]["services"]
            check(
                [e["weight"] for e in weights] == [first, 100 - first],
                "Wrong traffic weights",
            )
    elif name == "swe":
        import yaml

        for site in ("cn-hangzhou", "cn-shanghai"):
            conn = recipe.swe_connection(dict(config, SANDBOX_REGION=site))
            check(
                conn["api_url"] == f"https://api.{site}.sandbox.aliyuncs.com",
                "SWE region",
            )
        opts = yaml.safe_load((runtime.HERE / "demo.yaml").read_text())
        env = opts["environment"]
        check(
            env["cwd"] == "/testbed"
            and env["require_existing_cwd"]
            and env["environment_class"] == "e2b"
            and "getmoto_s_moto-7365" in env["image"],
            "SWE image",
        )
        with (
            patch.object(recipe, "instance_data") as data,
            patch.object(recipe, "settings"),
            patch.object(recipe, "grade", side_effect=[True, True]) as grader,
            patch.object(recipe, "solve", return_value="submission"),
        ):
            data.return_value = {"patch": "gold"}
            recipe.run({"USE_MODEL": "1"})
            check(
                [c.args[1] for c in grader.call_args_list] == ["gold", "submission"],
                "Gold then model",
            )
        with (
            patch.object(recipe, "instance_data", return_value={"patch": "gold"}),
            patch.object(recipe, "settings"),
            patch.object(recipe, "grade", return_value=False),
            patch.object(recipe, "solve") as solve,
        ):
            try:
                recipe.run({"USE_MODEL": "1"})
            except runtime.Invalid:
                pass
            solve.assert_not_called()
    elif name == "skill":
        files = recipe.entries()
        check(
            len(files) >= 4
            and all(
                any(f["path"].startswith(mount + "/") for f in files)
                for mount in recipe.MOUNTS
            ),
            "Skill discovery roots",
        )
    elif name == "chunks":
        import hashlib
        import io

        check(recipe.CHUNK == 25 * 1024 * 1024, "Expected documented chunk size")
        for payload in (b"", b"abcdefghij"):
            with (
                patch.object(recipe, "instance") as manager,
                patch.object(Path, "open", return_value=io.BytesIO(payload)),
                patch.object(recipe, "CHUNK", 4),
            ):
                box = manager.return_value.__enter__.return_value
                box.commands.run.return_value.stdout = hashlib.sha256(
                    payload
                ).hexdigest()
                recipe.run({"LOCAL_FILE": "demo.bin"})
                writes = box.files.write.call_args_list
                check(b"".join(c.args[1] for c in writes) == payload, "Chunk order")
                check(len(writes) == (3 if payload else 1), "Chunk count")
                if payload:
                    check(writes[0].kwargs["request_timeout"] == 300, "Chunk timeout")
    elif name == "oss":
        import hashlib
        import io

        check(
            isinstance(
                recipe.credentials(
                    {
                        "ALIBABA_CLOUD_ACCESS_KEY_ID": "dummy",
                        "ALIBABA_CLOUD_ACCESS_KEY_SECRET": "dummy",
                    }
                ),
                recipe.oss2.AuthV4,
            ),
            "OSS V4 AccessKey",
        )
        with (
            patch.object(recipe, "instance") as manager,
            patch.object(recipe.oss2, "Bucket") as bucket,
            patch.object(recipe.oss2, "resumable_upload") as upload,
            patch.object(Path, "open", return_value=io.BytesIO(b"data")),
        ):
            public, internal = Mock(), Mock()
            bucket.side_effect = [public, internal]
            public.object_exists.return_value = False
            public.get_object.return_value.read.return_value = (
                hashlib.sha256(b"data").hexdigest().encode()
            )
            recipe.run(
                dict(
                    config,
                    ALIBABA_CLOUD_ACCESS_KEY_ID="dummy",
                    ALIBABA_CLOUD_ACCESS_KEY_SECRET="dummy",
                    ALIBABA_CLOUD_SECURITY_TOKEN="dummy",
                    LOCAL_FILE="demo.bin",
                    OSS_BUCKET="demo",
                    TRANSFER_ID="sample",
                )
            )
            check(upload.call_args.kwargs["num_threads"] == 4, "Upload concurrency")
            check(
                [c.args[0] for c in internal.sign_url.call_args_list] == ["GET", "PUT"],
                "OSS directions",
            )
            check(
                "-internal." in bucket.call_args.args[1]
                and public.delete_object.call_count == 2,
                "Internal endpoint and cleanup",
            )
            check(
                manager.return_value.__enter__.return_value.commands.run.call_count
                == 3,
                "Remote processing",
            )
    elif name == "windows-screen":
        with (
            patch.object(recipe, "instance") as session,
            patch.object(recipe, "artifact") as artifact,
        ):
            box = session.return_value.__enter__.return_value
            box.commands.run.return_value.stdout = (
                '{"user":"fixture","session":1,"width":1024,"height":768}'
            )
            box.files.read.side_effect = [
                recipe.EXPECTED.encode("utf-8-sig"),
                b"\x89PNG\r\n\x1a\n",
            ]
            recipe.run(dict(config, WINDOWS_TEMPLATE="fixture"))
            check(
                box.files.write.call_args.args[1]
                != recipe.EXPECTED.encode("utf-8-sig"),
                "Notepad must perform the edit",
            )
            artifact.assert_called_once()
        check(
            "GetForegroundWindow" in recipe.PASTE
            and "SendWait" in recipe.PASTE
            and "Clipboard" in recipe.PASTE,
            "Foreground input required",
        )


def integration(projects):
    model_count = 0
    runtime = module(EXAMPLES / "lifecycle/runtime.py")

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
        runtime = module(path / "runtime.py")
        sys.modules["runtime"] = runtime
        try:
            runtime.connection({**config, "SANDBOX_REGION": "cn-hongkong"})
        except runtime.Invalid:
            check(path.name not in GITHUB_PROJECTS, "Expected Hong Kong support")
        else:
            check(path.name in GITHUB_PROJECTS, f"Unexpected region in {path}")
        recipe = module(path / "main.py")
        recipe.check()
        if hasattr(recipe, "validate_bailian"):
            bailian_checks(recipe, path.name, runtime, config)
            model_count += 1
        tutorial_checks(path.name, recipe, runtime, config)
        if path.name == "ghcr":
            release = {
                **config,
                "SANDBOX_REGION": "cn-hongkong",
                "SANDBOX_TEAM_ID": "test",
                "ALIBABA_CLOUD_ACCESS_KEY_ID": "offline",
                "ALIBABA_CLOUD_ACCESS_KEY_SECRET": "offline",
                "SOURCE_IMAGE": "ghcr.io/example/project/my-app:run-1-1",
                "GHCR_USERNAME": "example",
                "GHCR_PASSWORD": "offline",
            }
            recipe.validate(release)
            with (
                patch.object(recipe, "client") as client,
                patch.object(recipe, "instance") as instance,
            ):
                api = client.return_value
                api.create_template.return_value.body.template_id = "test-template"
                api.get_template.return_value.body.status.state = "ready"
                box = instance.return_value.__enter__.return_value
                box.commands.run.return_value.stdout = "sandbox-ok"
                box.commands.run.return_value.exit_code = 0
                recipe.run(release)
                instance.assert_called_once_with(release, "test-template", 900)
                box.commands.run.assert_called_once_with("echo sandbox-ok", timeout=60)
            for image in (
                "registry.invalid/demo/app:v1",
                "ghcr.io.invalid/demo/app:v1",
                "https://ghcr.io/demo/app:v1",
                "ghcr.io/demo/app",
                "ghcr.io/demo/app:v1\n",
            ):
                try:
                    recipe.check_image(image)
                except runtime.Invalid:
                    continue
                raise AssertionError("Accepted invalid GHCR image")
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
    check(model_count == 16, "Review model coverage")
    print("SDK imports, configuration, cleanup and protocol checks OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    projects = structure()
    if args.full:
        integration(projects)
