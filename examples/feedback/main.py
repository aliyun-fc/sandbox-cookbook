"""feedback"""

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
        box.files.write("/tmp/tags", "slow\nok\nslow\n")
        rows = box.commands.run(
            "sort /tmp/tags | uniq -c", timeout=10
        ).stdout.splitlines()
        counts = {tag: int(n) for n, tag in (row.split() for row in rows)}
        require(counts == {"slow": 2, "ok": 1}, "Wrong counts")
        print(counts)


if __name__ == "__main__":
    main(run, validate, check)
