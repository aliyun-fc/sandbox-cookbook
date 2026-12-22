"""checkpoint"""

import json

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
        items = [1, 2, 3, 4]
        state = {"cursor": 2, "subtotal": sum(items[:2])}
        path = "/tmp/checkpoint.json"
        box.files.write(path, json.dumps(state))
        other = Sandbox.connect(box.sandbox_id, timeout=TTL, **connection(cfg))
        saved = json.loads(other.files.read(path))
        value = saved["subtotal"] + sum(items[saved["cursor"] :])
        require(value == 10 and saved["cursor"] == 2, "Invalid checkpoint")
        print("resumed", saved["cursor"], "total", value)


if __name__ == "__main__":
    main(run, validate, check)
