"""Read-only offline railway terminology-to-source navigation; no standard text."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata
from urllib.parse import urlsplit

from .manifest import DATA_COMMIT, verify

NOTICE = ("非官方铁路术语及来源参考。只返回固定核验快照的题录、文书词形关联与出处，"
          "不提供、复述或解释标准正文；不作为现场操作、设计、检修、施工、合规或安全决策依据。")
SNAPSHOT_NOTICE = ("默认状态仅为各项 checked_at 当日已核记录，不是实时有效性判断。"
                   "指定 as_of 时只使用明确日期/状态证据；未证历史区间与超出快照日期均为 UNKNOWN。")
RELATIONS = {"EXACT_WORD_FORM", "TITLE_MATCH", "TOPIC_RELATED", "WORD_FORM_VARIANT"}
STATUSES = {"CURRENT", "PARTIALLY_REVISED", "UNKNOWN", "REPEALED", "NOT_YET_EFFECTIVE", "SUPERSEDED"}
KINDS = {"standard", "regulation", "statistical", "policy"}
RIGHTS = {"PUBLIC_METADATA_REFERENCE_ONLY", "OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE"}
FIELDS = set(("term_id", "term_zh", "reference_code", "title", "kind", "relation", "locator",
              "published", "effective", "repealed", "status_at_check", "checked_at",
              "replaces", "amendments", "source_urls", "notes", "rights_basis"))
AMENDMENT_FIELDS = {"announcement", "published", "effective", "source_urls"}
AMENDMENT_EVENT_FIELDS = {"announcement", "date", "url"}
HOSTS = {"www.stats.gov.cn", "hljca.miit.gov.cn", "legalinfo.moj.gov.cn", "www.samr.gov.cn", "std.sacinfo.org.cn", "std.samr.gov.cn", "openstd.samr.gov.cn", "source.nra.gov.cn", "www.nra.gov.cn",
         "xxgk.mot.gov.cn", "www.mee.gov.cn", "jtw.beijing.gov.cn", "snamr.shaanxi.gov.cn",
         "www.beijing.gov.cn", "www.mohurd.gov.cn", "www.yuxi.gov.cn", "zwfw.nra.gov.cn", "edu.sh.gov.cn", "www.ndls.org.cn"}
REVIEWED_PAGES = {
    "https://www.shanghai.gov.cn/gwk/search/content/45e2177ec30648c696ad6f5b5b9739a1",
    "https://service.shanghai.gov.cn/XingZhengWenDangKuJyh/XZGFDetails.aspx?docid=250103144726Bmq7gveARPxS65Ms2zC",
    "https://www.saac.gov.cn/daj/tzgg/201806/8e15bbbfcb8a42469e86871da8e8f98d.shtml",
    "https://www.ndrc.gov.cn/xxgk/zcfb/tz/201912/t20191218_1213696.html",
    "https://zfxxgk.ndrc.gov.cn/web/iteminfo.jsp?id=2252",
    "https://www.mofcom.gov.cn/zcfb/fwmy/art/2026/art_ca8792dffd654b4698ce2f3729bf03a4.html",
    "https://zwgk.mct.gov.cn/zfxxgkml/zykf/202304/t20230426_943427.html",
    "https://www.mofcom.gov.cn/zfxxgk/gkml/art/2025/art_bf87a0e36f5546e9a0dd62235eb5afb5.html",
    "https://www.ndrc.gov.cn/xxgk/zcfb/ghwb/201711/W020190905497942227465.pdf#page=11",
    "https://www.ndrc.gov.cn/xxgk/zcfb/ghwb/201711/t20171124_962243.html",
    "https://zwgk.mct.gov.cn/zfxxgkml/zykf/202606/t20260609_966191.html",
    "https://tjj.beijing.gov.cn/zwgkai/tjzd_31386/cgdczd/2011nb2012db_31559/jctjbbzd_31561/gmysdw_31562/202002/P020200214601595402501.pdf#page=127",
    "https://www.ndrc.gov.cn/fggz/fzzlgh/gjjzxgh/201705/t20170509_1196743.html",
    "https://www.ndrc.gov.cn/fggz/zcssfz/zcgh/201703/t20170302_1145757.html",
    "https://www.ndrc.gov.cn/xxgk/zcfb/tz/201407/t20140708_964175.html",
    "https://www.shhuangpu.gov.cn/uploadfile/edba2732-ea9b-4603-91f2-c4b73fbb7448/%E4%BA%A4%E9%80%9A%E8%BF%90%E8%BE%93%E3%80%81%E4%BB%93%E5%82%A8%E5%92%8C%E9%82%AE%E7%94%B5%E4%B8%9A%E7%BB%9F%E8%AE%A1%E6%8A%A5%E8%A1%A8%E5%88%B6%E5%BA%A6%EF%BC%882022%E5%B9%B4%E6%8A%A5%E5%92%8C2023%E5%AE%9A%E6%8A%A5%EF%BC%89%EF%BC%88%E5%8D%B0%E5%88%B7%E7%89%88%EF%BC%89.pdf#page=132",
    "https://zfxxgk.ndrc.gov.cn/web/iteminfo.jsp?id=19588",
    "https://cjjjd.ndrc.gov.cn/gongzuodongtai/quanweifabu/guanfangfabu/202607/t20260713_1406492.htm",
    "https://dalian.chinatax.gov.cn/art/2026/11/4/art_2893_715290.html",
    "https://fgk.chinatax.gov.cn/zcfgk/c100012/c5235333/content.html",
    "https://fgk.chinatax.gov.cn/zcfgk/c100012/c5253359/content.html",
    "https://liaoning.chinatax.gov.cn/art/2024/10/22/art_2623_134562.html",
    "https://www.ndrc.gov.cn/xxgk/zcfb/tz/202612/t20261221_1410721.html",
    "https://www.news.cn/politics/20241127/146fd61d192e4e64868e85750a83104e/c.html",
    "https://zwgk.mct.gov.cn/zfxxgkml/zykf/202012/t20201213_919358.html",
}
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
# Pinned after all reviewed metadata batches are present; no arbitrary input path.
DATA_SHA256 = "33ac091cbfaf388c8e8f3bc09dc2ff25901fdd937ee5c4c15c4f2fd67b4923a0"
RESOURCE = "standard_references.json"


def _pairs(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON field")
        obj[k] = v
    return obj


def _plain(value, limit, field):
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > limit:
        raise ValueError(f"invalid {field}")
    if any(unicodedata.category(c).startswith("C") for c in value):
        raise ValueError(f"invalid control character in {field}")
    return value


def _day(value, field, *, nullable=False):
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not ISO_DATE.fullmatch(value):
        raise ValueError(f"invalid {field}; use YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"invalid {field}; use valid Gregorian date") from exc


def _enum(value, allowed, field):
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(f"invalid {field}")


def _urls(values):
    if not isinstance(values, list) or not values or len(values) > 12:
        raise ValueError("invalid source_urls")
    for v in values:
        _plain(v, 1200, "source URL")
        parsed = urlsplit(v)
        if (parsed.scheme != "https" or (parsed.hostname not in HOSTS and v not in REVIEWED_PAGES) or parsed.netloc != parsed.hostname
                or not parsed.path.startswith("/") or any(c.isspace() for c in v)):
            raise ValueError("source URL must be an approved official HTTPS page")
    if len(values) != len(set(values)):
        raise ValueError("duplicate source URL")


def _dates(row):
    dates = {key: _day(row[key], key, nullable=True) for key in ("published", "effective", "repealed") if key in row}
    vals = [x for x in dates.values() if x is not None]
    if vals != sorted(vals):
        raise ValueError("inconsistent date sequence")
    return dates


def _card_index(cards):
    by_id = {}
    by_name = defaultdict(set)
    for card in cards:
        cid = _plain(card["card_id"], 100, "card ID")
        name = _plain(card["zh_display"], 180, "Chinese display")
        if cid in by_id:
            raise ValueError("duplicate card ID")
        by_id[cid] = name
        by_name[name].add(cid)
        # Only known editorial suffixes, never a guessed synonym or English form.
        bare = name.removesuffix("（中文编辑拟称）").removesuffix("（跨来源中文教学名）").removesuffix("（中文教学限定）")
        by_name[bare].add(cid)
    return by_id, by_name


def validate_records(records, by_id):
    if not isinstance(records, list) or not records:
        raise ValueError("nonempty association list required")
    seen = set()
    for row in records:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("unexpected or missing association field")
        tid = _plain(row["term_id"], 100, "term_id")
        zh = _plain(row["term_zh"], 180, "term_zh")
        if by_id.get(tid) != zh:
            raise ValueError("term ID / display mismatch")
        code = _plain(row["reference_code"], 120, "reference_code")
        _plain(row["title"], 200, "title")
        _plain(row["notes"], 800, "notes")
        _enum(row["kind"], KINDS, "kind")
        _enum(row["relation"], RELATIONS, "relation")
        _enum(row["status_at_check"], STATUSES, "status_at_check")
        _enum(row["rights_basis"], RIGHTS, "rights_basis")
        if row["kind"] == "standard" and row["rights_basis"] != "PUBLIC_METADATA_REFERENCE_ONLY":
            raise ValueError("standard relation must not assert text redistribution rights")
        if row["locator"] is not None:
            _plain(row["locator"], 160, "locator")
        if row["relation"] == "TOPIC_RELATED" and row["locator"] is not None:
            raise ValueError("topic-only association has no verified term locator")
        key = (tid, code)
        if key in seen:
            raise ValueError("duplicate term/reference version")
        seen.add(key)
        checked = _day(row["checked_at"], "checked_at")
        dates = _dates(row)
        published, effective, repealed = (dates.get(k) for k in ("published", "effective", "repealed"))
        if published is not None and published > checked:
            raise ValueError("published date after check")
        st = row["status_at_check"]
        if st in {"CURRENT", "PARTIALLY_REVISED"} and ((effective is not None and effective > checked)
                                                          or (repealed is not None and repealed <= checked)):
            raise ValueError("snapshot status conflicts with known dates")
        if st in {"REPEALED", "SUPERSEDED"} and repealed is not None and repealed > checked:
            raise ValueError("snapshot repeal status conflicts with date")
        if st == "NOT_YET_EFFECTIVE" and effective is not None and effective <= checked:
            raise ValueError("snapshot future-effect status conflicts with date")
        _urls(row["source_urls"])
        replaces = row["replaces"]
        if not isinstance(replaces, list) or len(replaces) > 100:
            raise ValueError("invalid replaces")
        for x in replaces:
            _plain(x, 120, "replaced reference")
        if len(replaces) != len(set(replaces)) or code in replaces:
            raise ValueError("duplicate/self-replaced code")
        amendments = row["amendments"]
        if not isinstance(amendments, list) or len(amendments) > 30:
            raise ValueError("invalid amendments")
        am_seen = set()
        for am in amendments:
            if not isinstance(am, dict) or set(am) not in (AMENDMENT_FIELDS, AMENDMENT_EVENT_FIELDS):
                raise ValueError("unexpected or missing amendment field")
            name = _plain(am["announcement"], 600, "amendment announcement")
            if name in am_seen:
                raise ValueError("duplicate amendment")
            am_seen.add(name)
            if set(am) == AMENDMENT_EVENT_FIELDS:
                # The source supplies an event date, not a verified publication/effective date.
                _day(am["date"], "amendment event date", nullable=True)
                _urls([am["url"]])
            else:
                am_dates = _dates(am)
                if am_dates.get("published") is not None and am_dates["published"] > checked:
                    raise ValueError("amendment published date after check")
                _urls(am["source_urls"])
    return records


def _status(row, as_of):
    checked = _day(row["checked_at"], "checked_at")
    if as_of is None:
        return row["status_at_check"], False, "SNAPSHOT_ONLY"
    if as_of > checked:
        return "UNKNOWN", True, "AFTER_CHECK_DATE"
    if as_of == checked:
        return row["status_at_check"], False, "CHECK_DATE_SNAPSHOT"
    dates = _dates(row)
    # Only actual dated repeal evidence is used to infer a prior status.
    if (dates.get("repealed") is not None and as_of >= dates["repealed"]
            and row["status_at_check"] in {"REPEALED", "SUPERSEDED"}):
        return row["status_at_check"], False, "DATED_REPEAL"
    if (dates.get("effective") is not None and dates.get("published") is not None
            and dates["published"] <= as_of < dates["effective"]):
        return "NOT_YET_EFFECTIVE", False, "DATED_FUTURE_EFFECT"
    # A dated start alone does not prove uninterrupted validity historically.
    return "UNKNOWN", False, "HISTORICAL_INTERVAL_NOT_VERIFIED"


class AssociationIndex:
    def __init__(self, cards, records):
        self.by_id, self.by_name = _card_index(cards)
        self.by_folded_id = defaultdict(set)
        for cid in self.by_id:
            self.by_folded_id[cid.casefold()].add(cid)
        self.records = defaultdict(list)
        for r in validate_records(records, self.by_id):
            self.records[r["term_id"]].append(r)

    def lookup(self, query: str, as_of: str | None = None) -> dict:
        response = {"status": "INVALID_QUERY", "query": query, "as_of": as_of, "term_data_commit": DATA_COMMIT, "association_sha256": DATA_SHA256,
                    "term_id": None, "term_zh": None, "items": [], "notice": NOTICE,
                    "snapshot_notice": SNAPSHOT_NOTICE}
        try:
            if not isinstance(query, str) or len(query) > 180:
                raise ValueError("query must be text of at most 180 characters")
            # Reject controls regardless of surrounding whitespace; only trim ordinary spaces.
            if any(unicodedata.category(c).startswith("C") for c in query):
                raise ValueError("query contains control character")
            term = _plain(query.strip(), 180, "query")
            when = _day(as_of, "as_of", nullable=True)
        except ValueError as exc:
            response["reason"] = str(exc)
            return response
        ids = set(self.by_name.get(term, ()))
        ids.update(self.by_folded_id.get(term.casefold(), ()))
        if len(ids) > 1:
            response.update(status="AMBIGUOUS", candidate_ids=sorted(ids))
            return response
        if not ids:
            response["status"] = "NOT_FOUND"
            return response
        cid = ids.pop()
        response.update(term_id=cid, term_zh=self.by_id[cid])
        if not self.records.get(cid):
            response["status"] = "NO_REFERENCES"
            return response
        for row in self.records[cid]:
            status, stale, basis = _status(row, when)
            # Copy all already-reviewed records; no standard body or inferred procedure.
            item = json.loads(json.dumps(row, ensure_ascii=False))
            item.update(status_as_of=status, status_basis=basis, stale=stale)
            response["items"].append(item)
        response["status"] = "STANDARD_REFERENCES"
        return response


def _load_index() -> AssociationIndex:
    here = Path(__file__).resolve().parent
    payload = here / "payload"
    verify(payload)
    # Load the existing read-only card parser without changing it or legacy tools.
    cards = runpy.run_path(str(payload / "card_demo.py"))["load_cards"]()
    resource = here / RESOURCE
    if resource.is_symlink() or not resource.is_file():
        raise ValueError("standard reference resource missing or non-regular")
    raw = resource.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DATA_SHA256:
        raise ValueError("standard reference resource checksum mismatch")
    return AssociationIndex(cards, json.loads(raw, object_pairs_hook=_pairs))


def main() -> None:
    parser = argparse.ArgumentParser(description=NOTICE, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--lookup", metavar="TERM_ID_OR_CHINESE")
    modes.add_argument("--stdio", action="store_true")
    parser.add_argument("--as-of", metavar="YYYY-MM-DD")
    args = parser.parse_args()
    # CLI JSON is UTF-8 even when redirected under a legacy Windows code page.
    # Do not alter the stdio MCP transport's own encoding.
    if args.lookup is not None:
        configure = getattr(sys.stdout, "reconfigure", None)
        if configure is not None:
            configure(encoding="utf-8", errors="strict")
    if args.stdio and args.as_of is not None:
        parser.error("--as-of is a per-query parameter; omit on stdio startup")
    try:
        index = _load_index()
    except (OSError, ValueError) as exc:
        print(f"Standard reference resources rejected: {exc}", file=sys.stderr)
        raise SystemExit(2)
    if args.lookup is not None:
        result = index.lookup(args.lookup, args.as_of)
        print(json.dumps(result, ensure_ascii=False))
        if result["status"] == "INVALID_QUERY":
            raise SystemExit(2)
    else:
        from mcp.server.fastmcp import FastMCP
        from mcp.types import ToolAnnotations
        server = FastMCP("RailTerms Standard References", log_level="WARNING")

        @server.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                                idempotentHint=True, openWorldHint=False))
        def lookup_standard_references(query: str, as_of: str | None = None) -> dict:
            """按唯一术语卡ID（不区分大小写）或完整中文词名（允许去编辑限定后缀，歧义不自动选择）查询已核标准题录、文书词形关联、版本及来源快照。as_of可选YYYY-MM-DD；不联网、不提供标准正文或现场/安全判断。"""
            return index.lookup(query, as_of)

        server.run(transport="stdio")


if __name__ == "__main__":
    main()
