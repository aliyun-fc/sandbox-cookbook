"""commands"""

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
        message = cfg.get("GREETING", "hello sandbox")
        result = box.commands.run(
            'printf "%s" "$GREETING"', envs={"GREETING": message}, timeout=10
        )
        require(result.exit_code == 0 and result.stdout == message, "Unexpected stdout")
        print("stdout matched")


if __name__ == "__main__":
    main(run, validate, check)
