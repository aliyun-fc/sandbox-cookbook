"""fibonacci"""

from e2b_code_interpreter import Sandbox as Interpreter
from runtime import connection, execute, instance, main, require

TTL = 90
PROGRAM = """a, b = 0, 1
for _ in range(20):
    a, b = b, a+b
print(a)"""


def template_id(cfg):
    return cfg.get("CODE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CODE_TEMPLATE")


def check():
    compile(PROGRAM, "remote", "exec")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Interpreter, internet=False) as box:
        value = execute(box, PROGRAM)
        require(value == "6765", "Unexpected interpreter output")
        print(value)


if __name__ == "__main__":
    main(run, validate, check)
