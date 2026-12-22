"""hello"""

from e2b_code_interpreter import Sandbox as Interpreter
from runtime import connection, execute, instance, main, require

TTL = 90
PROGRAM = """from pathlib import Path
root = Path('/tmp')
(root/'cookbook.txt').write_text('ok')
print('hello', next(root.glob('cookbook.txt')).name)"""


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
        require(value == "hello cookbook.txt", "Unexpected interpreter output")
        print(value)


if __name__ == "__main__":
    main(run, validate, check)
