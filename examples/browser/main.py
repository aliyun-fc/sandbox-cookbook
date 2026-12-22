"""browser"""

import json
import re
import time

from playwright.sync_api import sync_playwright
from runtime import HERE, Sandbox, artifact, connection, instance, main, need, require

TTL = 180


def template_id(cfg):
    return cfg.get("BROWSER_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set BROWSER_TEMPLATE")
    require(
        not (HERE / "output/screen.png").exists(), "Move the previous screenshot first"
    )
    require(cfg.get("DESKTOP_CHROME", "0") in {"0", "1"}, "Check DESKTOP_CHROME")
    if cfg.get("DESKTOP_CHROME") == "1":
        return
    need(cfg, "CDP_PORT")
    require(
        3000 <= int(cfg["CDP_PORT"]) <= 65535
        and cfg.get("CDP_PATH", "/").startswith("/"),
        "Check CDP settings",
    )


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def desktop_path(box):
    box.commands.run(
        "google-chrome --headless --user-data-dir=/tmp/cookbook-browser --remote-debugging-port=9222 about:blank",
        background=True,
        timeout=120,
    )
    for _ in range(25):
        info = box.commands.run(
            "curl -fsS --max-time 2 http://127.0.0.1:9222/json/version || true"
        ).stdout
        if "webSocketDebuggerUrl" in info:
            break
        time.sleep(0.4)
    else:
        raise RuntimeError("Chrome startup timeout")
    path = json.loads(info)["webSocketDebuggerUrl"].partition(":9222")[2]
    require(
        re.fullmatch(r"/devtools/browser/[a-f0-9-]{36}", path), "Unexpected CDP path"
    )
    box.files.write("/tmp/desktop_cdp.py", (HERE / "desktop_cdp.py").read_text())
    box.commands.run("python3 /tmp/desktop_cdp.py " + path, background=True, timeout=90)
    box.commands.run(
        "until test -f /tmp/cookbook-cdp-ready; do sleep 0.2; done", timeout=8
    )
    return path


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        desktop = cfg.get("DESKTOP_CHROME") == "1"
        path = desktop_path(box) if desktop else cfg.get("CDP_PATH", "/")
        host = box.get_host(3000 if desktop else int(cfg["CDP_PORT"]))
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(
                "wss://" + host + path,
                headers={"e2b-traffic-access-token": box.traffic_access_token},
                timeout=25000,
            )
            page = browser.new_page()
            try:
                page.set_content(
                    """<button onclick="this.textContent='Done'">Start</button>"""
                )
                page.get_by_text("Start").click(timeout=5000)
                require(page.locator("button").inner_text() == "Done", "Click failed")
                png = page.screenshot(timeout=8000)
            finally:
                page.close()
                browser.close()
        require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid screenshot")
        artifact("screen.png", png)


if __name__ == "__main__":
    main(run, validate, check)
