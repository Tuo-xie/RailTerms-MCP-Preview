"""Optional candidate indexes. Never load explanations or infer verified meanings."""
import csv
from functools import lru_cache
import re
import unicodedata


def normalize(text):
    return unicodedata.normalize("NFKC", text).upper().strip()


@lru_cache(maxsize=12)
def _pattern(labels):
    alternatives = []
    for label in sorted(labels, key=lambda s: (-len(s), s)):
        pattern = re.escape(label)
        if label[0].isascii() and label[0].isalnum():
            pattern = r"(?<![A-Z0-9])" + pattern
        if label[-1].isascii() and label[-1].isalnum():
            pattern += r"(?![A-Z0-9])"
        alternatives.append(pattern)
    return re.compile("|".join(alternatives))


def mentions(text, labels):
    """Prefer the longest match at each position within one collection."""
    names = frozenset(normalize(label) for label in labels) - {""}
    if not text or not names:
        return {}
    found = {}
    for match in _pattern(names).finditer(text):
        found.setdefault(match[0], match.start())
    return found


def read_candidates(data, group, fields, prefix):
    path = data / group / "candidates.tsv"
    if not path.exists():
        return []
    records = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        headers = reader.fieldnames or []
        if not set(fields) <= set(headers) or len(set(headers)) != len(headers):
            raise ValueError(f"{path}: 候选表头无效")
        for row in reader:
            rid = row[fields[0]]
            if (None in row or None in row.values() or not all(row[f].strip() for f in fields)
                    or rid in seen or not re.fullmatch(prefix + r"-[0-9]{4}", rid)):
                raise ValueError(f"{path}:{reader.line_num}: 候选记录无效")
            seen.add(rid)
            records.append({field: row[field] for field in fields})
    return records


def indexes(data):
    if data is None:
        return [], []
    abbreviations = read_candidates(data, "abbreviations", (
        "abbr_id", "abbreviation", "chinese_name", "domain", "verification_status"
    ), "ABR")
    pairs = read_candidates(data, "confusables", (
        "pair_id", "term_a", "term_b", "domain", "verification_status"
    ), "CONF")
    return abbreviations, pairs


def lookup(query, terms, abbreviations, pairs):
    text = normalize(query)
    cards = list(terms)
    # A longer confusable label must not hide a card or an abbreviation.
    hits = mentions(text, (row["name"] for row in cards))
    short = mentions(text, (row["abbreviation"] for row in abbreviations))
    pair_hits = mentions(text, (row[k] for row in pairs for k in ("term_a", "term_b")))
    items = [dict(row) for row in cards if normalize(row["name"]) in hits]
    items.sort(key=lambda row: hits[normalize(row["name"])])
    abbr = [row.copy() for row in abbreviations if normalize(row["abbreviation"]) in short]
    abbr.sort(key=lambda row: short[normalize(row["abbreviation"])])
    matched = []
    for row in pairs:
        count = sum(normalize(row[k]) in pair_hits for k in ("term_a", "term_b"))
        if count:
            matched.append(dict(row, matched_terms=count))
    matched.sort(key=lambda row: -row["matched_terms"])
    return {"status": "UNVERIFIED" if items or abbr or matched else "NOT_FOUND", "items": items,
            "abbreviations": abbr, "pairs": matched,
            "warning": "仅供编审。按字面列出候选，多义缩写须补充语境。候选关系和释义未经审核。"}
