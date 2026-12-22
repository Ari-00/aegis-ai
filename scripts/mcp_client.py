import os, sys, asyncio, json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def demo():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "backend.mcp_server"],
        env={k: os.environ[k] for k in ["AEGIS_EMAIL", "AEGIS_PASSWORD"]},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("search_documents", {"query": "backup"})
            print(result.content[0].text)
            return result.structuredContent or json.loads(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(demo())
