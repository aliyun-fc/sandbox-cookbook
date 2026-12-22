"""windows-screen"""

import base64
import re

from runtime import Sandbox, connection, instance, main, require

TTL = 300
PROGRAM = r"""$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$r = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
if ($r.Width -le 0 -or $r.Height -le 0) { throw 'no display' }
Write-Output ("{0}x{1}" -f $r.Width,$r.Height)"""


def template_id(cfg):
    return cfg.get("WINDOWS_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set WINDOWS_TEMPLATE")


def check():
    require(0 < TTL <= 600, "Invalid lifetime")


def run(cfg):
    with instance(cfg, template_id(cfg), TTL, Sandbox, internet=False) as box:
        encoded = base64.b64encode(PROGRAM.encode("utf-16le")).decode()
        size = box.commands.run(
            "powershell.exe -NoProfile -STA -EncodedCommand " + encoded, timeout=60
        ).stdout.strip()
        require(re.fullmatch(r"[1-9]\d*x[1-9]\d*", size), "Screen query failed")
        print(size)


if __name__ == "__main__":
    main(run, validate, check)
