"""Exercise an installed preview outside the checkout using the real SDK."""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def probe(args, expected):
    params = StdioServerParameters(command=sys.executable, args=["-m", "railterms", *args])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        checks = {
            "get_source": ({"query": "S05"}, "NOT_FOUND" if args else "NO_CATALOG"),
            "check_standard": ({"query": "DEMO-A", "as_of": "2029-01-01"}, expected),
            "search_terms": ({"query": "example"}, "NOT_FOUND"),
            "get_term": ({"query": "example"}, "NOT_FOUND"),
            "compare_terms": ({"left": "A", "right": "B"}, "NOT_FOUND"),
        }
        if {t.name for t in (await client.list_tools()).tools} != checks.keys():
            raise RuntimeError("Tool set changed")
        for name, (arguments, status) in checks.items():
            result = await client.call_tool(name, arguments)
            if result.isError or result.structuredContent.get("status") != status:
                raise RuntimeError(name)
            if args and name == "check_standard" and not result.structuredContent["demo"]:
                raise RuntimeError("Missing demo label")
        print("5 tools OK", expected)


if __name__ == "__main__":
    demo = Path(__file__).resolve().parents[1] / "examples/fictional.json"
    asyncio.run(probe([], "NO_CATALOG"))
    asyncio.run(probe(["--catalog", str(demo)], "废止"))
