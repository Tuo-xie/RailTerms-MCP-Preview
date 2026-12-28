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
    assert len(cards) == len({c["card_id"] for c in cards}) == 56
    assert Counter(c["source_license"] for c in cards) == {
        "CC0-1.0": 38, "CC-BY-4.0": 16, "CC-BY-3.0-IGO": 2}
    assert all(c["explanation"] and c["distinction"] and c["source_links"]
               and c["scope"] and c["zh_name_basis"] and c["attribution_and_changes"] for c in cards)
    assert all("非" in c["scope"] or "不表示" in c["scope"] for c in cards)
    by_id = {c["card_id"]: c for c in cards}
    assert "谢明生" in by_id["10.12677/ojtt.2020.93016#keyword-1"]["attribution_and_changes"]
    assert "林锦屏" in by_id["10.12677/sd.2020.101002#keyword-1"]["attribution_and_changes"]
    assert all(c["license_url"].startswith("https://creativecommons.org/") for c in cards)
    research_sources = {
        "10.12677/ojtt.2020.93016": ["空铁联运"],
        "10.12677/ojtt.2020.92010": ["枢纽车站", "客流特征"],
        "10.12677/sd.2020.101002": ["高铁旅游", "交通出行方式"],
    }
    for doi, names in research_sources.items():
        for i, name in enumerate(names, 1):
            card = by_id[f"{doi}#keyword-{i}"]
            assert card["zh_display"] == name and card["source_doi"] == doi
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            # A card's attribution must not include a different paper's DOI.
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in research_sources)
    assert "孙运豪" in by_id["10.12677/ojtt.2020.92010#keyword-2"]["attribution_and_changes"]
    assert "韩雨婕" in by_id["10.12677/sd.2020.101002#keyword-2"]["attribution_and_changes"]
    assert by_id["Q372314"]["zh_display"] == "客货混编列车"
    assert "繁简转换" in by_id["Q420962"]["zh_name_basis"]
    new_research_sources = {
        "10.3390/math12243947": ["railway-freight-transportation", "customer-segmentation", "rail-freight-product"],
        "10.3390/logistics5010011": ["multimodal-transport", "supply-chain", "transport-cost"],
        "10.3390/logistics10070145": ["road-to-rail-modal-shift", "door-to-door-service", "cargo-tracking"],
        "10.3390/su18126037": ["average-transport-distance", "modal-share"],
    }
    authors = {
        "10.3390/math12243947": "Weiya Chen",
        "10.3390/logistics5010011": "Anthony K. C. Beresford",
        "10.3390/logistics10070145": "Tawinan Simajaruk",
        "10.3390/su18126037": "Frantisek Brumercik",
    }
    third_research = []
    for doi, slugs in new_research_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            third_research.append(card)
            assert card["source_doi"] == doi and doi in card["source_locator"]
            assert authors[doi] in card["attribution_and_changes"]
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in list(research_sources) + list(new_research_sources))
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            assert all(link not in card["source_links"] for link in card["zh_name_source_links"])
            assert "不是原刊中文" in card["zh_name_basis"]
            assert "不覆盖中文旁证来源" in card["zh_name_source_notice"]
            if "跨来源中文教学名" in card["zh_display"]:
                assert "跨来源中文教学名" in card["zh_name_basis"] and card["zh_name_source_links"]
            else:
                assert "中文编辑拟称" in card["zh_name_basis"]
    assert sum("跨来源中文教学名" in c["zh_display"] for c in third_research) == 7
    assert sum("中文编辑拟称" in c["zh_display"] for c in third_research) == 4
    assert "中文编辑拟称" in by_id["Q687656"]["zh_display"]
    assert "繁简转换" in by_id["Q884259"]["zh_name_basis"]
    assert "繁简转换" in by_id["Q55488"]["zh_name_basis"]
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
        marked = [c for c in cards if c["zh_display"].endswith(
            ("（中文编辑拟称）", "（跨来源中文教学名）"))]
        assert len(marked) == 20
        for card in marked:
            bare = card["zh_display"].rsplit("（", 1)[0]
            r = await client.call_tool("lookup_education_card", {"query": bare})
            assert r.structuredContent["status"] == "EDUCATION_CARD"
            assert r.structuredContent["items"] == [card]
        for doi, names in research_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": " " + doi.upper() + " "})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(names)>1 else "EDUCATION_CARD")
            assert [item["zh_display"] for item in r.structuredContent["items"]] == names
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#keyword-{i}" for i in range(1,len(names)+1)]
        for doi, slugs in new_research_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == "AMBIGUOUS"
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for query in ("", "   ", "train", "pkm", "请介绍旅客列车", "../KNOWLEDGE-CARDS.md", "Q0", "https://example.org", "Q11837086", "candidate_id", "10.12677/sd.2020.101002#keyword-9", "Q10697785", "Q114646783", "Q7284235", "10.3390/math12243947#keyword-1", "ticket hall"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent == {"status": "NOT_FOUND", "notice": NOTICE, "items": []}
        r = await client.call_tool("write_file", {"path": "some.txt"})
        assert r.isError
    print(f"Real SDK {init.protocolVersion}: 56 cards, {count} exact calls, 20 marked bare names, 7 DOI calls (6 conflicts), 16 misses")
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
        filenames = ("KNOWLEDGE-CARDS.md", "KNOWLEDGE-CARDS-2.md", "KNOWLEDGE-CARDS-3.md")
        shutil.copyfile(SCRIPT.with_name(filenames[0]), p / filenames[0])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and not run.stdout
        # Test third-file absence as well as the earlier missing-second test.
        shutil.copyfile(SCRIPT.with_name(filenames[1]), p / filenames[1])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[2] in run.stderr and not run.stdout
        for name in filenames:
            for original in filenames:
                shutil.copyfile(SCRIPT.with_name(original), p / original)
            with (p / name).open("a", encoding="utf-8") as f:
                f.write("\nmodified\n")
            run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                                 capture_output=True, text=True, timeout=20)
            assert run.returncode != 0 and "校验失败" in run.stderr and name in run.stderr and not run.stdout
    print("Conflict, CLI provenance, missing explicit mode, tamper rejection OK")


if __name__ == "__main__":
    asyncio.run(check())
