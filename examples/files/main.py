"""files"""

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
        note = "沙箱笔记\nline 2\n"
        box.files.write("/tmp/note.txt", note)
        require(box.files.read("/tmp/note.txt") == note, "File mismatch")
        size = int(box.commands.run("wc -c < /tmp/note.txt", timeout=10).stdout)
        require(size == len(note.encode()), "Byte length mismatch")
        print("bytes", size)


if __name__ == "__main__":
    main(run, validate, check)
