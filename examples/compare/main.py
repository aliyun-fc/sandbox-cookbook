"""compare"""

import shlex

from runtime import Sandbox, connection, instance, main, require

TTL = 90


def template_id(cfg):
    return cfg.get("BASE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BASE_TEMPLATE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        for _ in range(2):
            for expr in ("sum(xs)", "sum(x for x in xs)"):
                code = f"print([{expr} for xs in [[],[1,-1],[2,3,4]]])"
                value = box.commands.run("python3 -c " + shlex.quote(code), timeout=10)
                require(value.stdout.strip() == "[0, 0, 9]", "Regression mismatch")
        print("2 rounds passed")


if __name__ == "__main__":
    main(run, validate, check)
