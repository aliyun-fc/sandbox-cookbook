"""browser"""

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
    need(cfg, "CDP_PORT")
    require(
        3000 <= int(cfg["CDP_PORT"]) <= 65535
        and cfg.get("CDP_PATH", "/").startswith("/"),
        "Check CDP settings",
    )


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        host = box.get_host(int(cfg["CDP_PORT"]))
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(
                "wss://" + host + cfg.get("CDP_PATH", "/"),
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
