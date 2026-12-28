"""Offline research keyword lookup. SPDX-License-Identifier: Apache-2.0"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

PINS = {
    "keywords.tsv": "fcbbbb9779b88d5c3930bbc1b7bef452b2965c711c5bb53d2ebb9841357d3a84",
    "ATTRIBUTION.md": "febdc6b35e116bf5917ed840f9d4064e7f9242b6abe5d0d3ac90e587b903c6c6",
}


def load_rows():
    texts = {}
    for name, digest in PINS.items():
        text = Path(__file__).with_name(name).read_text(encoding="utf-8")
        if hashlib.sha256(text.encode()).hexdigest() != digest:
            raise ValueError("研究关键词或归属文件校验失败")
        texts[name] = text
    return list(csv.DictReader(io.StringIO(texts["keywords.tsv"]), delimiter="\t"))


def lookup_research_keyword(rows, query):
    key = query.strip().casefold()
    return [row for row in rows if key and key in
            (row["zh_keyword"].casefold(), row["en_keyword"].casefold())]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="离线查询论文双语关键词", allow_abbrev=False)
    parser.add_argument("--lookup", required=True)
    args = parser.parse_args()
    try:
        items = lookup_research_keyword(load_rows(), args.lookup)
    except (OSError, ValueError):
        parser.error("请检查原始关键词表及 ATTRIBUTION.md 是否完整")
    print(json.dumps({
        "status": "RESEARCH_KEYWORDS_ONLY" if items else "NOT_FOUND",
        "notice": "仅为论文用词，非审定译名。题名片段仅供定位。复用请保留 ATTRIBUTION.md 及逐行署名。",
        "items": items,
    }, ensure_ascii=False, indent=2))
