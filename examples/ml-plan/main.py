"""ml-plan"""

import re

import httpx
from e2b_code_interpreter import Sandbox as Interpreter
from runtime import HERE, artifact, connection, execute, instance, main, need, require

TTL = 100
MODE = "plan"
TASK = "Fit linear regression for rooms [1,2,3], rents [600,900,1200]. Plot and predict rent for 4 rooms. Print the rounded integer prediction."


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


def request_code(cfg, task):
    messages = [
        {
            "role": "user",
            "content": task
            + " Use Python, numpy and matplotlib (Agg). Save a nonempty plot to /tmp/result.png. Print only the requested answer.",
        }
    ]
    if MODE == "plan":
        plan = chat(
            cfg,
            [
                {
                    "role": "user",
                    "content": "Plan in three short steps without code: " + task,
                }
            ],
            model=model_id(cfg, "BAILIAN_PLANNER_MODEL"),
        )["content"]
        require(plan.strip(), "Empty plan")
        messages[0]["content"] += "\nPlan:\n" + plan
    messages[0]["content"] += "\nReturn one fenced python block."
    message = chat(cfg, messages)
    blocks = re.findall(
        r"\x60{3}python\s*\n(.*?)\x60{3}", message["content"], re.DOTALL
    )
    require(len(blocks) == 1, "Expected one Python block")
    return blocks[0]


def template_id(cfg):
    return cfg.get("CODE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CODE_TEMPLATE")
    require(cfg.get("REPLAY", "0") in ("0", "1"), "REPLAY must be 0 or 1")
    if cfg.get("REPLAY") != "1":
        validate_bailian(cfg)
        model_id(cfg, "BAILIAN_PLANNER_MODEL")
    require(
        not (HERE / "output/result.png").exists(),
        "Move previous output/result.png first",
    )


def check():
    compile((HERE / "sample.py").read_text(encoding="utf-8"), "sample", "exec")
    require(MODE in ("code", "plan", "tool", "vision") and TASK, "Invalid task")


def run(cfg):
    replay = cfg.get("REPLAY") == "1"
    if replay:
        print("REPLAY: sample.py, no model calls")
        code = (HERE / "sample.py").read_text(encoding="utf-8")
    else:
        code = request_code(cfg, TASK)
    compile(code, "generated", "exec")
    with instance(cfg, template_id(cfg), TTL, Interpreter, internet=False) as box:
        answer = execute(box, code)
        require(answer == "1500", "Unexpected calculated answer")
        png = bytes(box.files.read("/tmp/result.png", format="bytes"))
        require(
            png.startswith(b"\x89PNG\r\n\x1a\n") and 100 < len(png) < 5000000,
            "Invalid plot",
        )
        artifact("result.png", png)
        print(answer)


if __name__ == "__main__":
    main(run, validate, check)
