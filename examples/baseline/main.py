"""baseline"""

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
        for name in ("bash", "python3", "git"):
            result = box.commands.run("command -v " + name, timeout=10)
            require(result.stdout.strip(), "Missing " + name)
            print(result.stdout.strip())
        answer = box.commands.run('python3 -c "print(6*7)"', timeout=10).stdout.strip()
        require(answer == "42", "Python check failed")
        print(answer)


if __name__ == "__main__":
    main(run, validate, check)
