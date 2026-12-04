import asyncio, json, socket, os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    for _ in range(90):
        try:
            with socket.create_connection(("127.0.0.1",9876),timeout=1): break
        except OSError: await asyncio.sleep(1)
    else: raise RuntimeError("Blender addon socket not reachable")
    params=StdioServerParameters(command="uvx",args=["--python","3.11","mcp-for-blender"],env=dict(os.environ))
    async with stdio_client(params) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            tools=await s.list_tools()
            assert any(x.name=="get_scene_info" for x in tools.tools)
            result=await s.call_tool("get_scene_info",{})
            payload=result.model_dump_json(indent=2)
            Path("out/mcp-response.json").write_text(payload)
            assert not result.isError and "WaraqaMCPProbe" in payload, payload
asyncio.run(main())
