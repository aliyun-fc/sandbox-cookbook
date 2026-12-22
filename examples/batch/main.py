"""batch"""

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
        box.files.write("/tmp/lines", "yes\nno\n" * 125)
        parts = []
        for start in range(0, 250, 100):
            script = (
                "from itertools import islice\n"
                "with open('/tmp/lines') as f:\n"
                f"    print(sum(line.strip()=='yes' for line in islice(f,{start},{start + 100})))"
            )
            parts.append(int(execute(box, script)))
        require(parts == [50, 50, 25], "Bad partial count")
        print(parts, sum(parts))


if __name__ == "__main__":
    main(run, validate, check)
