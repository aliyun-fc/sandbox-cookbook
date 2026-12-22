"""Short-lived browser handoff for a trusted, single-user machine."""

import asyncio
import secrets
import webbrowser
from pathlib import Path

import aiohttp
from aiohttp import web

PAGE = """<!doctype html><meta charset="utf-8">
<title>Windows Desktop</title>
<button disabled>接管</button> <span>正在连接</span>
<div style="height:90vh"></div>
<script type="module">
import RFB from './rfb.js';
const status=document.querySelector('span'), button=document.querySelector('button');
const {password,websocketUrl}=await (await fetch('./connection',{cache:'no-store'})).json();
const rfb=new RFB(document.querySelector('div'),websocketUrl,{credentials:{password}});
rfb.viewOnly=true;
rfb.scaleViewport=true;
rfb.resizeSession=false;
const timer=setTimeout(()=>rfb.disconnect(),15000);
rfb.addEventListener('connect',()=>{
 clearTimeout(timer); status.textContent='只读'; button.disabled=false;
});
rfb.addEventListener('securityfailure',()=>status.textContent='认证失败');
rfb.addEventListener('disconnect',()=>{button.disabled=true;status.textContent='连接结束';});
button.onclick=()=>{
 rfb.viewOnly=!rfb.viewOnly;
 status.textContent=rfb.viewOnly?'只读':'人工操作中';
 button.textContent=rfb.viewOnly?'接管':'交还';
};
window.addEventListener('pagehide',()=>rfb.disconnect(),{once:true});
</script>"""


async def handoff(box, directory):
    base = "/" + secrets.token_urlsafe(24) + "/"
    remote = "wss://" + box.get_host(6080) + "/websockify"
    password = box.files.read(
        r"C:\sandbox-system-setup\runtime\secrets\vnc-password"
    ).strip()
    token = box.traffic_access_token
    headers = {"e2b-traffic-access-token": token} if token else {}
    bundle = (Path(directory) / "rfb.js").read_bytes()
    app = web.Application()

    async def page(request):
        if request.host != host:
            raise web.HTTPForbidden()
        common = {
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
        }
        match request.match_info["file"]:
            case "":
                return web.Response(text=PAGE, content_type="text/html", headers=common)
            case "rfb.js":
                return web.Response(
                    body=bundle, content_type="text/javascript", headers=common
                )
            case "connection":
                return web.json_response(
                    {
                        "password": password,
                        "websocketUrl": "ws://" + host + base + "stream",
                    },
                    headers=common,
                )
            case _:
                raise web.HTTPNotFound()

    async def relay(source, target):
        async for message in source:
            if message.type == aiohttp.WSMsgType.BINARY:
                await target.send_bytes(message.data)
            else:
                break

    async def stream(request):
        if request.host != host or request.headers.get("Origin") != "http://" + host:
            raise web.HTTPForbidden()
        async with (
            aiohttp.ClientSession() as client,
            client.ws_connect(
                remote, headers=headers, protocols=("binary",)
            ) as upstream,
        ):
            ws = web.WebSocketResponse()
            await ws.prepare(request)
            tasks = [
                asyncio.create_task(relay(a, b))
                for a, b in ((ws, upstream), (upstream, ws))
            ]
            try:
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
                await ws.close()
            return ws

    app.router.add_get(base + "stream", stream)
    app.router.add_get(base + "{file:.*}", page)
    runner = web.AppRunner(app, access_log=None, shutdown_timeout=2)
    await runner.setup()
    try:
        await web.TCPSite(runner, "127.0.0.1", 0).start()
        host = f"127.0.0.1:{runner.addresses[0][1]}"
        if not webbrowser.open("http://" + host + base):
            raise RuntimeError("Browser required")
        await asyncio.to_thread(
            input,
            "Agent paused. Return control, close tab and press Enter to release. ",
        )
    finally:
        await runner.cleanup()
