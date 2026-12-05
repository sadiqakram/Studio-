"""Prove the MCP server reaches a live Blender scene, not just an open socket."""
import asyncio
import json
import os
import socket
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    host = os.environ.get("BLENDER_HOST", "127.0.0.1")
    port = int(os.environ.get("BLENDER_PORT", "9876"))
    for _ in range(90):
        try:
            with socket.create_connection((host, port), timeout=1):
                break
        except OSError:
            await asyncio.sleep(1)
    else:
        raise RuntimeError(f"Blender add-on socket not reachable at {host}:{port}")

    params = StdioServerParameters(
        command="uvx",
        args=["--python", "3.11", "mcp-for-blender"],
        env=dict(os.environ),
    )
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = await session.list_tools()
            if not any(tool.name == "get_scene_info" for tool in tools.tools):
                raise RuntimeError("The Blender MCP server did not expose get_scene_info")

            result = await session.call_tool("get_scene_info", {})
            payload = result.model_dump(mode="json")
            output = Path("out/mcp-response.json")
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(payload, indent=2), encoding="utf-8")

            # SDK v1 uses camelCase; v2 uses snake_case.
            is_error = payload.get("is_error", payload.get("isError"))
            if not isinstance(is_error, bool):
                raise RuntimeError(f"Unrecognized MCP error flag; see {output}")
            if is_error or "WaraqaMCPProbe" not in json.dumps(payload):
                raise RuntimeError(f"Blender did not return the expected scene; see {output}")
            print("PASS: live Blender scene returned WaraqaMCPProbe")


if __name__ == "__main__":
    asyncio.run(main())
