"""workspace"""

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
        root = "/tmp/project"
        box.files.make_dir(root)
        box.files.write(root + "/calc.py", "def double(x): return 2*x\n")
        box.files.write(
            root + "/test.py",
            "from calc import double\nassert double(3)==6\nprint('passed')\n",
        )
        result = box.commands.run("python3 test.py", cwd=root, timeout=10)
        require(result.stdout.strip() == "passed", "Test failed")
        print("passed")


if __name__ == "__main__":
    main(run, validate, check)
