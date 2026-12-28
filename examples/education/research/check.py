"""Exercise the standalone CLI. SPDX-License-Identifier: Apache-2.0"""
import json
from pathlib import Path
import subprocess
import sys

from lookup import load_rows, lookup_research_keyword


def query(term):
    cli = Path(__file__).with_name("lookup.py")
    raw = subprocess.check_output([sys.executable, "-X", "utf8", str(cli), "--lookup", term])
    return json.loads(raw)


if __name__ == "__main__":
    rows = load_rows()
    assert len(rows) == 5 and len({r["doi"] for r in rows}) == 3
    for row in rows:
        assert row["license"] == "CC-BY-4.0"
        assert row["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
        for field in ("zh_keyword", "en_keyword"):
            result = query(" " + row[field].upper() + " ")
            assert result["status"] == "RESEARCH_KEYWORDS_ONLY" and result["items"] == [row]
    (fragment,) = [r["en_title_fragment"] for r in rows if r["en_title_fragment"]]
    for term in ("", " 　", fragment, "Travel", "Q325358", "../keywords.tsv"):
        result = query(term)
        assert result["status"] == "NOT_FOUND" and result["items"] == []
    fixture = [dict(zh_keyword="甲", en_keyword="shared"),
               dict(zh_keyword="乙", en_keyword="SHARED")]
    assert lookup_research_keyword(fixture, "Shared") == fixture
    print("Research CLI OK: 10 exact, 6 misses, 1 synthetic conflict")
