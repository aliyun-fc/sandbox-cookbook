"""windows-notepad"""

import base64
import re

from runtime import HERE, Sandbox, artifact, connection, instance, main, require

TTL = 300
PROGRAM = r"""$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$r = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
if ($r.Width -le 0 -or $r.Height -le 0) { throw 'no display' }
$file = 'C:\Users\Public\demo.txt'
Set-Content -Path $file -Value 'sandbox desktop' -Encoding UTF8
$p = Start-Process notepad.exe -ArgumentList $file -PassThru
if (!$p.WaitForInputIdle(10000)) { throw 'window timeout' }
if ((Get-Content $file -Raw).Trim() -ne 'sandbox desktop') { throw 'text mismatch' }
$image = New-Object Drawing.Bitmap($r.Width, $r.Height)
$g = [Drawing.Graphics]::FromImage($image)
try {
  $g.CopyFromScreen($r.Location, [Drawing.Point]::Empty, $r.Size)
  $image.Save('C:\Users\Public\demo.png', [Drawing.Imaging.ImageFormat]::Png)
} finally { $g.Dispose(); $image.Dispose(); $p.CloseMainWindow() | Out-Null }
Write-Output ("{0}x{1}" -f $r.Width,$r.Height)"""


def template_id(cfg):
    return cfg.get("WINDOWS_TEMPLATE", "")


def validate(cfg):
    connection(cfg)
    require(template_id(cfg), "Set WINDOWS_TEMPLATE")
    require(
        not (HERE / "output/screen.png").exists(), "Move the previous screenshot first"
    )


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
        png = bytes(box.files.read(r"C:\Users\Public\demo.png", format="bytes"))
        require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid screenshot")
        artifact("screen.png", png)


if __name__ == "__main__":
    main(run, validate, check)
