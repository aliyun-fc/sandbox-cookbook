import base64
import json
import time

from runtime import HERE, Sandbox, artifact, connection, instance, main, need, require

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
    if not cfg.get("SNAPSHOT_SOURCE_ID"):
        need(cfg, "WINDOWS_TEMPLATE")
        require(not (HERE / "output/desktop.png").exists(), "Move previous screenshot")
    if cfg.get("NOVNC_DIR"):
        from pathlib import Path

        require(
            (Path(cfg["NOVNC_DIR"]) / "rfb.js").is_file(), "Check bundled noVNC module"
        )


ROOT = r"C:\Users\Public\desktop-demo"
FILE = ROOT + r"\result.txt"
EXPECTED = "桌面迁移示例\n订单 A+B (01)"
LAUNCH = r"""
Set-Location C:\Users\Public\desktop-demo
$proc=Start-Process notepad.exe -ArgumentList 'C:\Users\Public\desktop-demo\result.txt' -PassThru
[IO.File]::WriteAllText("$PWD\notepad.pid",$proc.Id.ToString())
$proc.WaitForExit()
"""
PASTE = r"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -Name Focus -Namespace Demo -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("user32.dll")]
public static extern bool SetForegroundWindow(System.IntPtr h);
[System.Runtime.InteropServices.DllImport("user32.dll")]
public static extern System.IntPtr GetForegroundWindow();
'@
$path='C:\Users\Public\desktop-demo\notepad.pid'
for ($i=0; $i -lt 100; $i++) {
    Start-Sleep -Milliseconds 250
    if (!(Test-Path $path)) {continue}
    $hwnd=(Get-Process -Id ([int](Get-Content $path -Raw))).MainWindowHandle
    if ($hwnd -ne 0) {break}
}
if (!$hwnd) {throw 'Window did not appear'}
[void][Demo.Focus]::SetForegroundWindow($hwnd)
Start-Sleep -Milliseconds 400
if ([Demo.Focus]::GetForegroundWindow() -ne $hwnd) {throw 'Wrong foreground window'}
[Windows.Forms.Clipboard]::SetText("桌面迁移示例"+[Environment]::NewLine+"订单 A+B (01)")
foreach ($key in '^a','^v','^s') {[Windows.Forms.SendKeys]::SendWait($key)}
"""
SCREEN = r"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$s=[Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap=[Drawing.Bitmap]::new($s.Width,$s.Height)
$ctx=[Drawing.Graphics]::FromImage($bitmap)
try {
    $ctx.CopyFromScreen($s.Location,[Drawing.Point]::Empty,$s.Size)
    $bitmap.Save('C:\Users\Public\desktop-demo\desktop.png',[Drawing.Imaging.ImageFormat]::Png)
} finally {$ctx.Dispose(); $bitmap.Dispose()}
"""


def check():
    for script in (INFO, LAUNCH, PASTE, SCREEN):
        require(
            script
            in base64.b64decode(powershell(script).split()[-1]).decode("utf-16le"),
            "PowerShell encoding",
        )


def run(cfg):
    if cfg.get("SNAPSHOT_SOURCE_ID"):
        opts = connection(cfg)
        opts["request_timeout"] = 300
        snap = Sandbox.create_snapshot(cfg["SNAPSHOT_SOURCE_ID"], **opts)
        print("snapshot", snap.snapshot_id, flush=True)
        with instance(cfg, snap.snapshot_id, 900, Sandbox, request_timeout=300) as copy:
            desktop_info(copy)
            if cfg.get("NOVNC_DIR"):
                import asyncio

                from viewer import handoff

                asyncio.run(handoff(copy, cfg["NOVNC_DIR"]))
        return
    with instance(
        cfg, cfg["WINDOWS_TEMPLATE"], 600, Sandbox, request_timeout=1200
    ) as box:
        desktop_info(box)
        box.files.make_dir(ROOT)
        box.files.write(FILE, "待填写".encode("utf-8-sig"))
        box.commands.run(powershell(LAUNCH), background=True, timeout=540)
        box.commands.run(powershell(PASTE), timeout=60)
        for _ in range(20):
            raw = box.files.read(FILE, format="bytes")
            if raw.decode("utf-8-sig").replace("\r\n", "\n") == EXPECTED:
                break
            time.sleep(0.5)
        else:
            raise ValueError("Notepad did not save input")
        box.commands.run(powershell(SCREEN), timeout=60)
        png = bytes(box.files.read(ROOT + r"\desktop.png", format="bytes"))
        require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Screenshot invalid")
        artifact("desktop.png", png)
        if cfg.get("NOVNC_DIR"):
            import asyncio

            from viewer import handoff

            asyncio.run(handoff(box, cfg["NOVNC_DIR"]))


if __name__ == "__main__":
    main(run, validate, check)
