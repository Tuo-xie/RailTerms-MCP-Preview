from typing import Any
import argparse
import sqlite3
from importlib.metadata import version
from datetime import date
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .core import Catalog


def main():
    parser = argparse.ArgumentParser()
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--catalog", type=Path, help="本地 UTF-8 JSON 目录")
    inputs.add_argument("--draft-data", type=Path, help="本地编审用 data 目录")
    parser.add_argument("--version", action="version", version=version("railterms-mcp"))
    args = parser.parse_args()
    try:
        catalog = Catalog(args.draft_data, catalog=args.catalog)
    except (OSError, ValueError, IndexError, sqlite3.Error) as exc:
        if args.catalog is not None:
            parser.error("QUERY_FAILED: 请检查本地目录路径、编码、格式和版本关系")
        parser.error(f"无法载入本地数据，请检查目录和记录格式。{exc}")
    server = FastMCP("RailTerms", log_level="WARNING",
                     instructions="仅供资料检索。目录不能证明条款，UNVERIFIED 仅供编审。")

    @server.tool()
    async def search_terms(query: str, review_query: bool = False) -> dict[str, Any]:
        """按片段或编号查找。编审模式下 review_query=true 可从问句提取术语、缩写与易混对。"""
        if review_query:
            return catalog.review_query(query)
        return catalog.search(query)

    @server.tool()
    async def get_term(query: str) -> dict[str, Any]:
        """按完整名称或编号精确匹配。草稿不可视为标准定义。"""
        return catalog.search(query, True)

    @server.tool()
    async def compare_terms(left: str, right: str) -> dict[str, Any]:
        """并排查阅两个名称或编号的草稿和待核问题，不推断关系。"""
        return catalog.compare(left, right)

    @server.tool()
    async def get_source(query: str) -> dict[str, Any]:
        """输入来源编号、完整标准名或含年份标准号。SUCCESSOR_ONLY 仅指向后继版本。仅提供目录信息。"""
        return catalog.source(query)

    @server.tool()
    async def check_standard(query: str, as_of: date | None = None) -> dict[str, Any]:
        """按来源编号、完整标准名或含年份标准号查询指定日期，默认今天。UNKNOWN 时不能用快照冒充当日状态。"""
        return catalog.check(query, as_of or date.today())

    server.run(transport="stdio")
