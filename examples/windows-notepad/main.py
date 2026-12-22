import base64
import json

from runtime import Sandbox, connection, instance, main, need, require

INFO = r"""
Add-Type -AssemblyName System.Windows.Forms
$bounds = [Windows.Forms.Screen]::PrimaryScreen.Bounds
@{user=[Security.Principal.WindowsIdentity]::GetCurrent().Name
  session=(Get-Process -Id $PID).SessionId
  x=$bounds.X; y=$bounds.Y; width=$bounds.Width
  height=$bounds.Height} | ConvertTo-Json -Compress
"""


def powershell(script):
    text = "$ErrorActionPreference='Stop'\n" + script
    return (
        "powershell.exe -NoProfile -NonInteractive -STA -EncodedCommand "
        + base64.b64encode(text.encode("utf-16le")).decode()
    )


def desktop_info(box):
    data = json.loads(box.commands.run(powershell(INFO), timeout=60).stdout)
    require(
        data["user"]
        and data["session"] is not None
        and min(data["width"], data["height"]) > 0,
        "Missing Windows session",
    )
    print(data)


def validate(cfg):
    connection(cfg)
    need(cfg, "WINDOWS_TEMPLATE")


def check():
    require("EncodedCommand" in powershell(INFO), "PowerShell encoding")


def run(cfg):
    with instance(
        cfg, cfg["WINDOWS_TEMPLATE"], 600, Sandbox, request_timeout=1200
    ) as box:
        desktop_info(box)
        if cfg.get("PAUSE_FOR_BROWSER") == "1":
            input(
                "Open this Windows Base session in the console. Press Enter to release. "
            )


if __name__ == "__main__":
    main(run, validate, check)
