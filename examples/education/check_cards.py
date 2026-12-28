"""Real SDK smoke test for the source-only education card example. SPDX-License-Identifier: Apache-2.0"""
import asyncio
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from card_demo import load_cards, lookup_cards, NOTICE

SCRIPT = Path(__file__).resolve().with_name("card_demo.py")


async def check():
    cards = load_cards()
    assert len(cards) == 11
    assert Counter(c["source_license"] for c in cards) == {
        "CC0-1.0": 7, "CC-BY-4.0": 2, "CC-BY-3.0-IGO": 2}
    assert all(c["explanation"] and c["distinction"] and c["source_links"]
               and c["scope"] and c["zh_name_basis"] and c["attribution_and_changes"] for c in cards)
    assert all("非" in c["scope"] or "不表示" in c["scope"] for c in cards)
    by_id = {c["card_id"]: c for c in cards}
    assert "谢明生" in by_id["10.12677/ojtt.2020.93016"]["attribution_and_changes"]
    assert "林锦屏" in by_id["10.12677/sd.2020.101002"]["attribution_and_changes"]
    assert all(c["license_url"].startswith("https://creativecommons.org/") for c in cards)
    count = 0
    params = StdioServerParameters(command=sys.executable, args=["-B", str(SCRIPT), "--stdio"])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        init = await client.initialize()
        tools = (await client.list_tools()).tools
        assert [t.name for t in tools] == ["lookup_education_card"]
        ann = tools[0].annotations
        assert ann.readOnlyHint and ann.destructiveHint is False and ann.openWorldHint is False
        assert not (await client.list_resources()).resources
        assert not (await client.list_resource_templates()).resourceTemplates
        assert not (await client.list_prompts()).prompts
        for card in cards:
            for field in ("card_id", "zh_display", "en_original"):
                query = "  " + card[field].upper() + "  "
                r = await client.call_tool("lookup_education_card", {"query": query})
                assert not r.isError
                expected = lookup_cards(cards, query)
                assert r.structuredContent == expected
                assert r.structuredContent["status"] == "EDUCATION_CARD"
                assert r.structuredContent["items"] == [card]
                count += 1
        for query in ("夜间卧铺列车", "铁路博物馆"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            item = r.structuredContent["items"][0]
            assert "编辑拟称" in item["zh_display"] and "编辑拟称" in item["zh_name_basis"]
        for query in ("", "   ", "train", "pkm", "请介绍旅客列车", "../KNOWLEDGE-CARDS.md", "Q0", "https://example.org"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent == {"status": "NOT_FOUND", "notice": NOTICE, "items": []}
        r = await client.call_tool("write_file", {"path": "some.txt"})
        assert r.isError
    print(f"Real SDK {init.protocolVersion}: 11 cards, {count} exact calls, 2 editorial names, 8 misses")
    # Independent same-label fixture tests conflict behavior, not the shipped card table.
    fixture = copy.deepcopy(cards[:2])
    fixture[1]["zh_display"] = fixture[0]["zh_display"]
    r = lookup_cards(fixture, fixture[0]["zh_display"])
    assert r["status"] == "AMBIGUOUS" and len(r["items"]) == 2
    assert lookup_cards(fixture, fixture[1]["card_id"])["items"] == [fixture[1]]
    # Exercise the exact CLI entry point without needing MCP imports at startup.
    run = subprocess.run([sys.executable, "-B", str(SCRIPT), "--lookup", "吨公里"],
                         capture_output=True, text=True, check=True, timeout=10)
    assert json.loads(run.stdout)["items"][0]["source_license"] == "CC-BY-3.0-IGO"
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        shutil.copyfile(SCRIPT, p / SCRIPT.name)
        # Without an explicit mode, no data file is read even if absent.
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name)],
                             capture_output=True, text=True, timeout=10)
        assert run.returncode == 2 and "FileNotFoundError" not in run.stderr
        shutil.copyfile(SCRIPT.with_name("KNOWLEDGE-CARDS.md"), p / "KNOWLEDGE-CARDS.md")
        with (p / "KNOWLEDGE-CARDS.md").open("a", encoding="utf-8") as f:
            f.write("\nmodified\n")
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=10)
        assert run.returncode != 0 and "校验失败" in run.stderr and not run.stdout
    print("Conflict, CLI provenance, missing explicit mode, tamper rejection OK")


if __name__ == "__main__":
    asyncio.run(check())
