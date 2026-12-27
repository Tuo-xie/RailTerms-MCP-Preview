"""Local JSON metadata only. Never resolve source locators."""
from datetime import date
import json
import unicodedata


def normalized(value):
    return "".join(unicodedata.normalize("NFKC", value).upper().split()).replace("—", "-")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def validate(row):
    required = {"id", "code", "title", "version", "source", "snapshot_status"}
    dates = {"published", "effective", "repealed", "verified_at"}
    if (not isinstance(row, dict) or not required <= row.keys()
            or row.keys() - required - dates - {"successor", "conflict"}
            or any(not isinstance(row[k], str) or not normalized(row[k]) for k in required)
            or row["snapshot_status"] not in ("现行", "废止", "尚未实施", "UNKNOWN")
            or not isinstance(row.get("conflict", False), bool)
            or not isinstance(row.get("successor", ""), str)):
        raise ValueError("invalid record")
    for k in dates:
        value = row.setdefault(k, None)
        if value is not None:
            if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
                raise ValueError("invalid date")
    start, end, stamp = (row[k] for k in ("effective", "repealed", "verified_at"))
    state = row["snapshot_status"]
    if ((start and end and start >= end)
            or (row["published"] and start and row["published"] > start)
            or (stamp and state != "UNKNOWN" and (
                (end and (stamp >= end) != (state == "废止"))
                or (start and (stamp < start) != (state == "尚未实施"))))):
        row["conflict"] = True


class LocalCatalog:
    def __init__(self, path):
        self.records = {}
        self.keys = {}
        self.titles = {}
        if path is None:
            return
        if str(path).replace("\\", "/").startswith("//") or not path.is_file():
            raise ValueError("local file required")
        with path.open("rb") as stream:
            data = stream.read(4_000_001)
        if len(data) > 4_000_000:
            raise ValueError("catalog too large")
        try:
            doc = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)
        except RecursionError as exc:
            raise ValueError("nested catalog") from exc
        if (not isinstance(doc, dict) or set(doc) != {"schema", "demo", "records"}
                or doc["schema"] != "catalog-v1" or type(doc["demo"]) is not bool
                or not isinstance(doc["records"], list)):
            raise ValueError("invalid catalog")
        for row in doc["records"]:
            validate(row)
            row["demo"] = doc["demo"]
            row["depth"] = "虚构演示，非真实标准" if doc["demo"] else "用户目录自述，未独立核验"
            for k in {normalized(row["id"]), normalized(row["code"])}:
                if k in self.keys:
                    raise ValueError("duplicate key")
                self.keys[k] = row
            self.records[row["id"]] = row
            self.titles.setdefault(normalized(row["title"]), []).append(row)
        done = set()
        for sid in self.records:
            chain = set()
            while sid is not None and sid not in done:
                if sid in chain or sid not in self.records:
                    raise ValueError("invalid successor chain")
                chain.add(sid)
                sid = self.records[sid].get("successor")
            done.update(chain)

    def lookup(self, query, day=None):
        q = normalized(query)
        if not q:
            return {"status": "QUERY_FAILED"}
        if not self.records:
            return {"status": "NO_CATALOG"}
        matches = [self.keys[q]] if q in self.keys else self.titles.get(q, [])
        if not matches:
            return {"status": "NOT_FOUND"}
        if len(matches) > 1:
            return {"status": "AMBIGUOUS", "items": [dict(r) for r in matches]}
        row, = matches
        stamp = row["verified_at"]
        result = dict(row)
        if day is not None:
            when = day.isoformat()
            result.update(as_of=when, stale=bool(stamp and when > stamp))
        if row.get("conflict"):
            return dict(result, status="SOURCE_CONFLICT")
        if not stamp:
            return dict(result, status="UNVERIFIED")
        if day is None:
            return result
        if when > stamp:
            return dict(result, status="UNKNOWN", reason="AFTER_VERIFICATION")
        status = "UNKNOWN"
        if when == stamp:
            status = row["snapshot_status"]
        elif row["repealed"] and when >= row["repealed"]:
            status = "废止"
        elif row["effective"]:
            if when < row["effective"]:
                status = "尚未实施"
            elif row["repealed"] or row["snapshot_status"] == "现行":
                status = "现行"
        return dict(result, status=status)
