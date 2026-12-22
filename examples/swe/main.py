"""Run the documented SWE-bench task with mini-SWE-agent's E2B backend."""

import json
import os
import re
import shlex
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

import yaml
from runtime import HERE, connection, main, need, require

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


def instance_data(cfg):
    data = json.loads(
        Path(cfg.get("INSTANCE_FILE", HERE / "instance.json")).expanduser().read_text()
    )
    require(
        len(data) == 1 and data[0]["instance_id"] == "getmoto__moto-7365",
        "Use the documented instance",
    )
    record = data[0]
    need(record, "problem_statement", "patch", "test_patch", "base_commit")
    require(
        re.fullmatch("7f6c9cb1[0-9a-f]{32}", record["base_commit"]),
        "Incomplete or different base commit",
    )
    for group in ("FAIL_TO_PASS", "PASS_TO_PASS"):
        names = record[group]
        if isinstance(names, str):
            names = json.loads(names)
        require(
            isinstance(names, list) and names and all("::" in n for n in names),
            "Invalid test metadata",
        )
        record[group] = names
    return record


def swe_connection(cfg):
    conn = connection(cfg)
    require(
        conn["domain"]
        in {"cn-shanghai.sandbox.aliyuncs.com", "cn-hangzhou.sandbox.aliyuncs.com"},
        "Use Hangzhou or Shanghai with a Team that can pull the documented image",
    )
    return conn


def settings(cfg):
    conn = swe_connection(cfg)
    os.environ.update(
        E2B_API_KEY=conn["api_key"],
        E2B_DOMAIN=conn["domain"],
        E2B_API_URL=conn["api_url"],
        MSWEA_SILENT_STARTUP="1",
        MSWEA_GLOBAL_CONFIG_DIR=str(HERE / "output" / "mswea"),
        LITELLM_LOCAL_MODEL_COST_MAP="True",
    )
    from minisweagent.config import builtin_config_dir
    from minisweagent.utils.serialize import recursive_merge

    defaults = yaml.safe_load(
        (builtin_config_dir / "benchmarks/swebench.yaml").read_text()
    )
    local = yaml.safe_load((HERE / "demo.yaml").read_text())
    merged = recursive_merge(defaults, local)
    merged["model"]["model_name"] = "openai/" + model_id(cfg)
    merged["model"]["model_kwargs"]["api_base"] = (
        f"https://{bailian_host(cfg)}/compatible-mode/v1"
    )
    return merged


def validate(cfg):
    connection(cfg)
    require(cfg.get("USE_MODEL", "0") in ("0", "1"), "USE_MODEL must be 0 or 1")
    if cfg.get("USE_MODEL") == "1":
        validate_bailian(cfg)
        require(
            not any((HERE / n).exists() for n in ("out.patch", "traj.json")),
            "Archive earlier patch and trajectory",
        )
    instance_data(cfg)
    settings(cfg)


@contextmanager
def fresh(opts, timeout):
    from minisweagent.environments import get_environment

    env = get_environment(dict(opts["environment"], timeout=timeout))
    try:
        print("template", env.template, "sandbox", env.sandbox.sandbox_id, flush=True)
        yield env
    finally:
        env.cleanup()


def solve(cfg, record, opts):
    from minisweagent.agents.default import DefaultAgent
    from minisweagent.models.litellm_model import LitellmModel

    os.environ["OPENAI_API_KEY"] = cfg["DASHSCOPE_API_KEY"]
    with fresh(opts, 120) as env:
        agent = DefaultAgent(
            LitellmModel(**opts["model"]),
            env,
            **dict(opts["agent"], output_path=HERE / "traj.json"),
        )
        answer = agent.run(record["problem_statement"])
        patch = answer.get("submission") or ""
        print(
            answer.get("exit_status"),
            "calls",
            agent.n_calls,
            "patch bytes",
            len(patch.encode()),
        )
        require(
            patch.strip(),
            "Agent returned an empty patch. Check exit status and traj.json.",
        )
        with (HERE / "out.patch").open("x") as f:
            f.write(patch)
        return patch


def score(record, report):
    passed = Counter(re.findall(r"^PASSED (.+?)(?: - .*)?$", report, re.MULTILINE))
    totals = {}
    resolved = True
    for group in ("FAIL_TO_PASS", "PASS_TO_PASS"):
        names = record[group]
        count = 0
        for test in names:
            key = test.strip().strip("'\"")
            if passed[key]:
                count += 1
                passed[key] -= 1
        totals[group] = f"{count}/{len(names)}"
        resolved &= bool(names) and count == len(names)
    return {"resolved": resolved, **totals}


def grade(record, patch, opts):
    require(patch.strip(), "Empty submission")
    base = record["base_commit"]
    tests = set(re.findall(r"^\+\+\+ b/(.+)$", record["test_patch"], re.MULTILINE))
    require(tests, "No test patch targets")
    files = tests | {
        name.split("::")[0]
        for group in ("FAIL_TO_PASS", "PASS_TO_PASS")
        for name in record[group]
    }
    require(
        all(re.fullmatch(r"tests/[\w/.-]+\.py", f) and ".." not in f for f in files),
        "Unexpected test path",
    )
    with fresh(opts, 1800) as env:

        def execute(cmd, timeout=300):
            res = env.execute({"command": cmd}, timeout=timeout)
            require(res["returncode"] == 0, "Grading infrastructure or patch failure")
            return res["output"]

        execute(
            f'git reset --hard {base} && git clean -fd && test "$(git rev-parse HEAD)" = {base}'
        )
        env.sandbox.files.write("/tmp/model.patch", patch)
        execute("git apply /tmp/model.patch || patch --batch -p1 -i /tmp/model.patch")
        execute("git checkout HEAD -- " + shlex.join(sorted(tests)))
        env.sandbox.files.write("/tmp/test.patch", record["test_patch"])
        execute("git apply /tmp/test.patch")
        cmd = "python -m pytest -rA -q --no-header " + shlex.join(sorted(files))
        execute(cmd + " > /tmp/res.log 2>&1; rc=$?; test $rc -le 1", 1800)
        report = env.sandbox.files.read("/tmp/res.log")
        require(
            re.search("^(PASSED|FAILED|ERROR) ", report, re.MULTILINE),
            "Incomplete pytest report",
        )
        result = score(record, report)
        print(json.dumps(result))
        return result["resolved"]


def check():
    sample = {"FAIL_TO_PASS": ["a::one"], "PASS_TO_PASS": ["a::two"]}
    require(
        score(sample, "PASSED a::one\nPASSED a::two")["resolved"],
        "Grader positive control",
    )
    require(
        not score(sample, "PASSED a::one\nFAILED a::two")["resolved"],
        "Regression was ignored",
    )


def run(cfg):
    record = instance_data(cfg)
    opts = settings(cfg)
    require(grade(record, record["patch"], opts), "Gold control failed")
    if cfg.get("USE_MODEL") == "1":
        patch = solve(cfg, record, opts)
        require(grade(record, patch, opts), "Model patch did not resolve issue")
    else:
        print("Gold only, Agent not run")


if __name__ == "__main__":
    main(run, validate, check)
