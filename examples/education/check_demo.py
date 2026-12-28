"""Run from a source checkout with the MCP SDK. SPDX-License-Identifier: Apache-2.0"""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from metadata_demo import load_facts


async def check():
    rows = load_facts()
    assert len(rows) == len({r["qid"] for r in rows}) == 15
    assert sum(not r["zhwiki_sitelink_title"] for r in rows) == 4
    count = 0
    script = Path(__file__).resolve().with_name("metadata_demo.py")
    params = StdioServerParameters(command=sys.executable, args=[str(script), "--stdio"])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert [t.name for t in tools] == ["lookup_metadata"]
        assert tools[0].annotations.readOnlyHint
        assert not (await client.list_resources()).resources
        assert not (await client.list_prompts()).prompts
        for row in rows:
            assert set(row) == {"qid", "en_label", "zhwiki_sitelink_title",
                                "revision", "permalink", "source_license"}
            assert row["source_license"] == "CC0-1.0"
            for field in ("qid", "en_label", "zhwiki_sitelink_title"):
                if not row[field]:
                    continue
                count += 1
                query = " " + row[field].upper() + " "
                result = await client.call_tool("lookup_metadata", {"query": query})
                data = result.structuredContent
                expected = [r for r in rows if query.strip().casefold() in {
                    r["qid"].casefold(), r["en_label"].casefold(), r["zhwiki_sitelink_title"].casefold()
                }]
                assert data["status"] == "METADATA_ONLY" and data["items"] == expected
                assert "站点标题" in data["notice"]
        for query in ("", "  \t　", "train", "../facts.tsv", "https://example.org", "Q0"):
            result = await client.call_tool("lookup_metadata", {"query": query})
            data = result.structuredContent
            assert data["status"] == "NOT_FOUND" and data["items"] == []
    assert count == 41
    print("Independent stdio OK: 15 rows, 41 exact calls, 6 misses")

    # Only this test subprocess substitutes synthetic rows, never the shipped TSV.
    fixture = """
import metadata_demo as demo
demo.load_facts = lambda: [
    dict(qid="A", en_label="shared", zhwiki_sitelink_title="同名"),
    dict(qid="B", en_label="other", zhwiki_sitelink_title="同名"),
    dict(qid="C", en_label="SHARED", zhwiki_sitelink_title=""),
    dict(qid="D", en_label="different", zhwiki_sitelink_title="shared"),
]
demo.main()
"""
    params = StdioServerParameters(command=sys.executable, cwd=str(script.parent),
                                   args=["-c", fixture, "--stdio"])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        for query, ids in [("同名", ["A", "B"]), ("shared", ["A", "C", "D"]), ("", [])]:
            result = await client.call_tool("lookup_metadata", {"query": query})
            assert [item["qid"] for item in result.structuredContent["items"]] == ids
    print("Synthetic stdio OK: duplicate title, cross-field overlap, blank")


if __name__ == "__main__":
    asyncio.run(check())
