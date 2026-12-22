"""lifecycle"""

from runtime import Sandbox, connection, instance, main, require

TTL = 90


def template_id(cfg):
    return cfg.get("CODE_TEMPLATE", "code-interpreter-v1")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set CODE_TEMPLATE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def exercise(cfg, template):
    with instance(cfg, template, TTL, Sandbox, internet=False) as box:
        require(box.get_info().sandbox_id == box.sandbox_id, "Instance mismatch")
        other = Sandbox.connect(box.sandbox_id, timeout=TTL, **connection(cfg))
        other.files.write("/tmp/session", "session-ok")
        require(
            other.commands.run("cat /tmp/session").stdout.strip() == "session-ok",
            "Command failed",
        )
        require(box.files.read("/tmp/session") == "session-ok", "Session mismatch")
        print("session-ok")


def run(cfg):
    exercise(cfg, "code-interpreter-v1")
    if template_id(cfg) != "code-interpreter-v1":
        exercise(cfg, template_id(cfg))


if __name__ == "__main__":
    main(run, validate, check)
