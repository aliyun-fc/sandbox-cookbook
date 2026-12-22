"""session"""

from e2b_code_interpreter import Sandbox as Interpreter
from runtime import connection, execute, instance, main, require

TTL = 90


def template_id(cfg):
    return cfg.get("CODE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CODE_TEMPLATE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Interpreter, internet=False) as box:
        count = execute(box, "units=[10,20,30]; print(len(units))")
        require(count == "3", "Setup failed")
        value = execute(box, "print(sum(units), sum(units)//len(units))")
        require(value == "60 20", "Session state missing")
        print(count, value)


if __name__ == "__main__":
    main(run, validate, check)
