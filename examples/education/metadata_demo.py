"""Optional offline Wikidata metadata example. SPDX-License-Identifier: Apache-2.0"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from typing import Any

DIGEST = "3d470f8a5657e8102f211c7fe5599e0d600bbba750d2d38544a325cc97c34081"


def load_facts():
    text = Path(__file__).with_name("facts.tsv").read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != DIGEST:
        raise ValueError("教育样例校验失败，请检查随附的 facts.tsv")
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def main():
    parser = argparse.ArgumentParser(description="离线查询十五个 Wikidata 项目的结构化元数据", allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stdio", action="store_true", help="启动独立教育示例 MCP")
    mode.add_argument("--lookup", metavar="QUERY", help="精确查询 QID、英文标签或中文站点标题")
    args = parser.parse_args()
    rows = load_facts()

    def lookup_metadata(query: str) -> dict[str, Any]:
        """按完整 QID、英文标签或中文站点标题查源。标题仅供定位，不作审定译名。"""
        key = query.strip().casefold()
        fields = ("qid", "en_label", "zhwiki_sitelink_title")
        hits = [r for r in rows if key and any(r[f] and r[f].casefold() == key for f in fields)]
        return {
            "status": "METADATA_ONLY" if hits else "NOT_FOUND",
            "notice": "仅供教育查源。中文站点标题不作审定译名。无标准定义或操作指导。",
            "items": hits,
        }

    if args.lookup is not None:
        print(json.dumps(lookup_metadata(args.lookup), ensure_ascii=False, indent=2))
        return

    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    server = FastMCP("Wikidata Education", log_level="WARNING")
    server.tool(annotations=ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, openWorldHint=False, idempotentHint=True
    ))(lookup_metadata)
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
