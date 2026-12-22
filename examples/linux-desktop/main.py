"""linux-desktop"""

from e2b_desktop import Sandbox as Desktop
from runtime import HERE, artifact, connection, instance, main, require

TTL = 180


def template_id(cfg):
    return cfg.get("LINUX_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set LINUX_TEMPLATE")
    require(
        not (HERE / "output/screen.png").exists(), "Move the previous screenshot first"
    )


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Desktop, internet=False) as box:
        width, height = box.get_screen_size()
        x, y = width // 2, height // 2
        box.move_mouse(x, y)
        px, py = box.get_cursor_position()
        require(abs(px - x) <= 2 and abs(py - y) <= 2, "Pointer mismatch")
        print(width, height, px, py)
        png = bytes(box.screenshot())
        require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid screenshot")
        artifact("screen.png", png)


if __name__ == "__main__":
    main(run, validate, check)
