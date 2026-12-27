import re
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path

from . import review

from .local import LocalCatalog

try:
    from .internal import DATES, PUBLISHED
except ModuleNotFoundError as exc:
    if exc.name != __package__ + ".internal":
        raise
    DATES = PUBLISHED = None

DASHES = str.maketrans("—–−‐", "----")


def key(text):
    return "".join(unicodedata.normalize("NFKC", text).upper().split())


class Catalog:
    def __init__(self, drafts: Path | None = None, *, catalog: Path | None = None):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE sources(id TEXT PRIMARY KEY, code TEXT UNIQUE, title TEXT,
                url TEXT, snapshot_status TEXT, note TEXT);
            CREATE TABLE terms(id TEXT PRIMARY KEY, name TEXT, draft TEXT, peer TEXT,
                review_question TEXT, leads TEXT);
        """)
        self.local = None
        if catalog is not None or DATES is None:
            if drafts is not None:
                raise ValueError("编审资料仅可与配套内部目录一起使用")
            self.local = LocalCatalog(catalog)
            self.snapshot = None
        else:
            self._internal_sources()
        if drafts:
            self.load_drafts(drafts)
        self.abbreviations, self.pairs = review.indexes(drafts)
        self.db.commit()
        self.db.execute("PRAGMA query_only=ON")

    def _internal_sources(self):
        doc = Path(__file__).with_name("sources.md").read_text(encoding="utf8")
        self.snapshot = date.fromisoformat(re.search(r"\d{4}-\d\d-\d\d", doc)[0])
        for line in doc.splitlines():
            if line.startswith("| S"):
                _, sid, ref, state, note, _ = map(str.strip, line.split("|"))
                code, title, url = re.fullmatch(
                    r"\[((?:GB|TB)/T [\d.]+-\d{4}) (.+)\]\((https://[^)]+)\)", ref
                ).groups()
                self.db.execute("INSERT INTO sources VALUES(?,?,?,?,?,?)",
                                (sid, code, title, url, state, note))

    def load_drafts(self, data):
        known = {r["id"] for r in self.db.execute("SELECT id FROM sources")}
        for line in (data / "candidates.md").read_text(encoding="utf8").splitlines():
            if not line.startswith("|") or line.startswith(("| 编号", "| ---")):
                continue
            _, pair, _, question, leads, _ = map(str.strip, line.split("|"))
            refs = set(re.findall(r"S[0-9]+", leads))
            if not refs or not refs <= known:
                raise ValueError(f"{pair}: 来源编号缺失或未知 {refs - known}")
            ids = pair.split(" / ")
            if len(ids) != 2 or any(not re.fullmatch(r"C[0-9]{2}", t) for t in ids):
                raise ValueError(pair)
            for tid, peer in (ids, ids[::-1]):
                card = (data / "drafts" / f"{tid}.md").read_text(encoding="utf8")
                heading, _, name = card.partition("\n")[0].partition(" · ")
                if heading != f"# {tid}" or not name.strip():
                    raise ValueError(f"{tid}: 卡片标题无效")
                draft = re.split(r"## (?:待核释义|供审核的解释)\n", card)[1].split("\n##")[0].strip()
                if not draft or draft.startswith("## "):
                    raise ValueError(f"{tid}: 释义为空")
                self.db.execute("INSERT INTO terms VALUES(?,?,?,?,?,?)",
                                (tid, name, draft, peer, question, leads))

    def source(self, query):
        if self.local is not None:
            return self.local.lookup(query)
        q = key(query).translate(DASHES)
        rows = list(self.db.execute("SELECT * FROM sources ORDER BY id"))
        for row in rows:
            if q in (row["id"], key(row["code"])):
                return self._record(row)
        titles = [r for r in rows if q == key(r["title"]).translate(DASHES)]
        if len(titles) == 1:
            return self._record(titles[0])
        if titles:
            return {"status": "AMBIGUOUS", "items": [self._record(r) for r in titles]}
        # A successor's note is not an independent record for the old edition.
        for row in rows:
            old = re.search(r"全部代替 ((?:GB|TB)/T [0-9.]+-[0-9]{4})", row["note"])
            if old and q == key(old[1]):
                return {"status": "SUCCESSOR_ONLY", "requested_code": old[1],
                        "successor": row["id"], "successor_source": self._record(row)}
        return {"status": "NOT_FOUND"}

    def _record(self, row):
        return dict(row, verified_at=self.snapshot.isoformat(), depth="目录，未核条文")

    def check(self, query, day):
        if self.local is not None:
            return self.local.lookup(query, day)
        source = self.source(query)
        if source.get("status") == "SUCCESSOR_ONLY":
            return dict(source, status="UNKNOWN", match="SUCCESSOR_ONLY",
                        as_of=day.isoformat(), stale=day > self.snapshot)
        if "id" not in source:
            return source
        start, end, successor = DATES.get(source["id"], (None, None, None))
        status = "UNKNOWN"
        if day == self.snapshot:
            status = source["snapshot_status"]
        elif day < self.snapshot:
            if end and day.isoformat() >= end:
                status = "废止"
            elif start and source["snapshot_status"] == "现行":
                status = "尚未实施" if day.isoformat() < start else "现行"
        return dict(source, status=status, as_of=day.isoformat(), effective=start,
                    published=PUBLISHED.get(source["id"]),
                    repealed=end, successor=successor, stale=day > self.snapshot)

    def search(self, query, exact=False):
        q = key(query)
        hits = []
        for row in self.db.execute("SELECT * FROM terms"):
            name = key(row["name"])
            if q in (row["id"], name):
                hits.append((0, dict(row)))
            elif not exact and q and q in name:
                hits.append((1, dict(row)))
        hits.sort(key=lambda x: x[0])
        return {"status": "UNVERIFIED" if hits else "NOT_FOUND",
                "warning": "仅供编审，线索不证明定义。未命中不代表术语不存在。",
                "items": [row for _, row in hits]}

    def review_query(self, query):
        terms = self.db.execute("SELECT id, name, peer FROM terms ORDER BY id")
        return review.lookup(query, terms, self.abbreviations, self.pairs)

    def compare(self, left, right):
        a, b = [self.search(x, True)["items"] for x in (left, right)]
        if len(a) != 1 or len(b) != 1:
            return {"status": "NOT_FOUND" if not a or not b else "AMBIGUOUS"}
        if a[0]["id"] == b[0]["id"]:
            return {"status": "SAME_CONCEPT"}
        paired = a[0]["peer"] == b[0]["id"]
        return {"status": "UNVERIFIED", "items": a + b,
                "review_question": a[0]["review_question"] if paired else None,
                "warning": "仅供并排审阅，尚无已核验的辨析结论。"}
