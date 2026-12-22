"""linux-desktop"""

import re
import time
import webbrowser

from e2b import CommandExitException, Template
from e2b_desktop import Sandbox as Desktop
from runtime import HERE, artifact, connection, instance, main, region, require

TTL = 600


def template_id(cfg):
    return cfg.get("LINUX_TEMPLATE", "")


def desktop_options(cfg):
    opts = connection(cfg)
    if cfg.get("DESKTOP_STREAM") == "1":
        domain = cfg.get("DESKTOP_DOMAIN", "")
        require(
            re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", domain),
            "Set your bound DESKTOP_DOMAIN",
        )
        opts.update(api_url="https://api." + domain, domain=domain)
    return opts


def validate(cfg):
    desktop_options(cfg)
    require(template_id(cfg), "Set LINUX_TEMPLATE")
    if cfg.get("BUILD_DESKTOP") == "1":
        require(region(cfg) == "cn-beijing", "Use Beijing for this image")
    require(
        not (HERE / "output/screen.png").exists(), "Move the previous screenshot first"
    )


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    template = template_id(cfg)
    if cfg.get("BUILD_DESKTOP") == "1":
        build = Template.build(
            Template().from_image(
                "fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/desktop:v0.0.53"
            ),
            name=template,
            cpu_count=4,
            memory_mb=8192,
            skip_cache=False,
            **desktop_options(cfg),
        )
        template = build.template_id
        print("template", template)
    streaming = cfg.get("DESKTOP_STREAM") == "1"

    class BoundDesktop:
        @staticmethod
        def create(**opts):
            opts.update(desktop_options(cfg))
            return Desktop.create(**opts)

    with instance(
        cfg,
        template,
        TTL,
        BoundDesktop,
        internet=True,
        allowed_host="help.aliyun.com",
        public_port=streaming,
    ) as box:
        print("screen", box.get_screen_size(), "cursor", box.get_cursor_position())
        box.move_mouse(640, 400)
        box.left_click()
        box.write("echo hello")
        box.press("enter")
        box.launch("google-chrome", "https://help.aliyun.com/")
        for _ in range(30):
            try:
                ids = box.get_application_windows("google-chrome")
            except CommandExitException:
                ids = []
            if ids and ids[0]:
                break
            time.sleep(1)
        require(ids, "Chrome did not open")
        wid = int(ids[0])
        print(
            box.commands.run(
                f"xprop -id {wid} WM_NORMAL_HINTS && xdotool getwindowgeometry {wid}"
            ).stdout
        )
        box.press(["ctrl", "l"])
        box.write("https://help.aliyun.com/")
        box.press("enter")
        for _ in range(20):
            title = box.get_window_title(str(wid))
            if "阿里云" in title or "Alibaba Cloud" in title:
                break
            time.sleep(1)
        else:
            raise ValueError("Chrome did not load the help center")
        time.sleep(2)
        png = bytes(box.screenshot())
        require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid screenshot")
        artifact("screen.png", png)
        if streaming:
            box.stream.start(require_auth=True)
            try:
                key = box.stream.get_auth_key()
                for view in (True, False):
                    url = box.stream.get_url(auth_key=key, view_only=view)
                    require(webbrowser.open(url), "Browser unavailable")
                    input(
                        "Read-only view. Close tab, then press Enter. "
                        if view
                        else "Manual control. Close tab, then press Enter. "
                    )
            finally:
                box.stream.stop()
            print("Agent resumed", box.get_cursor_position())


if __name__ == "__main__":
    main(run, validate, check)
