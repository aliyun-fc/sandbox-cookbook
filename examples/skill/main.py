"""skill"""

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
        root = "/home/user/.claude/skills/format-note"
        box.files.make_dir(root)
        for version in ("v1", "v2"):
            body = f"---\nname: format-note\ndescription: Format a note\n---\nPrefix notes with {version}.\n"
            box.files.write(root + "/SKILL.md", body)
            require(box.files.read(root + "/SKILL.md") == body, "Skill update failed")
            print(version)


if __name__ == "__main__":
    main(run, validate, check)
