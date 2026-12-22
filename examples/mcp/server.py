"""Minimal local stdio adapter, never write diagnostics to protocol stdout."""

import logging
import sys
from contextlib import redirect_stdout

from mcp.server.fastmcp import FastMCP
from runtime import instance, load

logging.getLogger("httpx").setLevel(logging.WARNING)
server = FastMCP("notes", log_level="WARNING")


@server.tool()
def read_note() -> str:
    """Write and read a synthetic note in an ephemeral Alibaba Cloud sandbox."""
    cfg = load()
    try:
        with (
            redirect_stdout(sys.stderr),
            instance(cfg, cfg.get("BASE_TEMPLATE", "code-interpreter-v1"), 90) as box,
        ):
            box.files.write("/tmp/mcp-note", "note-ok")
            return box.files.read("/tmp/mcp-note")
    except Exception:  # noqa: BLE001 - keep raw SDK errors out of tool responses
        raise RuntimeError("Sandbox note operation failed") from None


if __name__ == "__main__":
    server.run(transport="stdio")
