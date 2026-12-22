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


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        box.files.write("/tmp/session", "session-ok")
        info = box.get_info()
        require(info.sandbox_id == box.sandbox_id, "Instance mismatch")
        other = Sandbox.connect(box.sandbox_id, timeout=TTL, **connection(cfg))
        require(other.files.read("/tmp/session") == "session-ok", "Session mismatch")
        print("session-ok")


if __name__ == "__main__":
    main(run, validate, check)
