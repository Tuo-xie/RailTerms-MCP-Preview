"""Standalone tests for the data-free RailTerms-MCP technical preview candidate."""

from __future__ import annotations

import asyncio
from datetime import date
import json
from pathlib import Path
import socket
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import pytest
from railterms import Catalog

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "fictional.json"
EXPECTED_TOOLS = {
    "search_terms",
    "get_term",
    "compare_terms",
    "get_source",
    "check_standard",
}


def _copy_demo(tmp_path: Path, **changes) -> Path:
    doc = json.loads(DEMO.read_text(encoding="utf-8"))
    if changes:
        doc["records"][0].update(changes)
    path = tmp_path / "演示 目录.json"
    path.write_bytes(
        b"\xef\xbb\xbf"
        + json.dumps(doc, ensure_ascii=False, indent=2).replace("\n", "\r\n").encode("utf-8")
    )
    return path


@pytest.mark.parametrize(
    "day,expected",
    [
        ("2027-12-31", "尚未实施"),
        ("2028-01-01", "现行"),
        ("2028-12-31", "现行"),
        ("2029-01-01", "废止"),
        ("2030-01-01", "废止"),
        ("2030-01-02", "UNKNOWN"),
    ],
)
def test_fictional_catalog_lifecycle(tmp_path: Path, day: str, expected: str):
    c = Catalog(catalog=_copy_demo(tmp_path))
    ans = c.check("DEMO-A", date.fromisoformat(day))
    assert ans["status"] == expected
    assert ans["demo"] is True
    assert ans["stale"] is (expected == "UNKNOWN")
    assert ans["successor"] == "DEMO-B"


def test_empty_and_invalid_catalog(tmp_path: Path):
    empty = tmp_path / "empty.json"
    empty.write_text('{"schema":"catalog-v1","demo":false,"records":[]}', encoding="utf-8")
    assert Catalog(catalog=empty).source("DEMO-A") == {"status": "NO_CATALOG"}

    broken = tmp_path / "broken.json"
    broken.write_bytes(b"\xff\xfe")
    proc = subprocess.run(
        [sys.executable, "-m", "railterms", "--catalog", str(broken)],
        capture_output=True,
        timeout=15,
    )
    assert proc.returncode == 2
    assert b"QUERY_FAILED" in proc.stderr


def test_source_url_is_never_fetched(tmp_path: Path, monkeypatch):
    def blocked(*args, **kwargs):
        pytest.fail("unexpected network call")

    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    monkeypatch.setattr(socket.socket, "connect", blocked)
    c = Catalog(catalog=_copy_demo(tmp_path, source="https://example.invalid/no-fetch"))
    assert c.source("DEMO-A")["source"] == "https://example.invalid/no-fetch"


def test_stdio_five_tools_empty_and_demo(tmp_path: Path):
    demo_copy = _copy_demo(tmp_path)

    async def run():
        # Empty default mode
        p_empty = StdioServerParameters(command=sys.executable, args=["-m", "railterms"])
        async with stdio_client(p_empty) as streams, ClientSession(*streams) as session:
            await session.initialize()
            assert {t.name for t in (await session.list_tools()).tools} == EXPECTED_TOOLS
            r = await session.call_tool("check_standard", {"query": "DEMO-A", "as_of": "2029-01-01"})
            assert not r.isError
            assert r.structuredContent["status"] in ("NO_CATALOG", "NOT_FOUND")

        # Fictional local catalog mode
        p_demo = StdioServerParameters(
            command=sys.executable, args=["-m", "railterms", "--catalog", str(demo_copy)]
        )
        async with stdio_client(p_demo) as streams, ClientSession(*streams) as session:
            await session.initialize()
            assert {t.name for t in (await session.list_tools()).tools} == EXPECTED_TOOLS
            r = await session.call_tool("check_standard", {"query": "DEMO-A", "as_of": "2029-01-01"})
            assert not r.isError
            assert r.structuredContent["status"] == "废止"
            assert r.structuredContent["demo"] is True

    asyncio.run(run())
