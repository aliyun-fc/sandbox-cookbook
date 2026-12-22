"""ledger"""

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
        box.files.write("/tmp/events.csv", "a,100\nb,-30\nb,-30\n")
        amount = execute(
            box,
            "import csv\n"
            "with open('/tmp/events.csv') as f:\n"
            "    entries = dict(csv.reader(f))\n"
            "print(sum(map(int,entries.values())))",
        )
        require(amount == "70", "Balance mismatch")
        print(amount)


if __name__ == "__main__":
    main(run, validate, check)
