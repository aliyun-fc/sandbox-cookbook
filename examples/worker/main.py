"""worker"""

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
        script = """if mkdir /tmp/job-1 2>/dev/null; then
            echo done >> /tmp/job-1/result && echo accepted
        else
            test -s /tmp/job-1/result && echo duplicate
        fi"""
        for expected in ("accepted", "duplicate"):
            value = box.commands.run(script, timeout=10).stdout.strip()
            require(value == expected, "Unexpected delivery state")
            print(value)
        require(box.files.read("/tmp/job-1/result") == "done\n", "Repeated write")


if __name__ == "__main__":
    main(run, validate, check)
