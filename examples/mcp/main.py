"""mcp"""

import sys

from mcp.client.stdio import stdio_client
from runtime import HERE, connection, main, require

from mcp import ClientSession, StdioServerParameters


async def invoke(cfg):
    settings = StdioServerParameters(
        command=sys.executable,
        args=[str(HERE / "server.py")],
        env={
            k: cfg[k]
            for k in (
                "SANDBOX_REGION",
                "BASE_TEMPLATE",
                "E2B_API_KEY",
                "E2B_API_URL",
                "E2B_DOMAIN",
            )
            if k in cfg
        },
    )
    async with (
        stdio_client(settings) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        names = [t.name for t in (await session.list_tools()).tools]
        require(names == ["read_note"], "Unexpected tools")
        result = await session.call_tool("read_note", {})
        require(
            not result.isError and result.content[0].text == "note-ok",
            "MCP read failed",
        )
        print(names[0], result.content[0].text)


def validate(cfg):
    connection(cfg)


def check():
    require((HERE / "server.py").is_file(), "Missing server")


def run(cfg):
    import asyncio

    asyncio.run(invoke(cfg))


if __name__ == "__main__":
    main(run, validate, check)
