"""Optional offline introductory knowledge-card example. SPDX-License-Identifier: Apache-2.0"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

DIGEST = "299761f2e2a2b66b5bc4afca6c167e128d353cb10a3051c6aec3b99c654a5d13"
NOTICE = "仅供一般教育。非审定术语、标准定义或现场业务依据；中英文不一定可互换。"
FILENAME = "KNOWLEDGE-CARDS.md"
SECOND_FILENAME = "KNOWLEDGE-CARDS-2.md"
SECOND_DIGEST = "2051d2f029c99c9ffd85266bdd5749c9a572fad67d3b58963359fd914354a164"
THIRD_FILENAME = "KNOWLEDGE-CARDS-3.md"
THIRD_DIGEST = "ddeb01fdc8d76709e9fa3696b71c052598cd35d41451fa8021ebce20d3170dc2"
FOURTH_FILENAME = "KNOWLEDGE-CARDS-4.md"
FOURTH_DIGEST = "1322b82458d9e5373867470afd370b95bfc720f041a361fa04420e461f72ab98"
FIFTH_FILENAME = "KNOWLEDGE-CARDS-5-GB.md"
FIFTH_DIGEST = "4e0ce95b252aeee98babe350f64282f32b994ac82cd90fc89ba4faad98f2a3b1"
SIXTH_FILENAME = "KNOWLEDGE-CARDS-6.md"
SIXTH_DIGEST = "786cca3d9b2d4450692446bd513436f7f071590f252bacc43235dd88abbfcb58"
SEVENTH_FILENAME = "KNOWLEDGE-CARDS-7.md"
SEVENTH_DIGEST = "b64075d78a1c2ac689ed3411ef24c228433b259dd994b1e765e343fc4c01e583"
EIGHTH_FILENAME = "KNOWLEDGE-CARDS-8-EU.md"
EIGHTH_DIGEST = "7dd6970068e1f6eec0f78469c3e9291a7462042b66acc2e660bfd86445069abb"
NINTH_FILENAME = "KNOWLEDGE-CARDS-9-EU.md"
NINTH_DIGEST = "fe86be17d651152d9355635a11032932867fb80ea28c9d082c5b3cc2c9bf4cb9"
TENTH_FILENAME = "KNOWLEDGE-CARDS-10.md"
TENTH_DIGEST = "35f6ac90fd08460c4b8463a468eddd98ea36e7aa7044f5c3ae1bf40cfe6f9d81"
ELEVENTH_FILENAME = "KNOWLEDGE-CARDS-11-CN.md"
ELEVENTH_DIGEST = "7316db3c533c852cd855d99283b11846dd108d7acf9c20209b26784603d3b02f"
TWELFTH_FILENAME = "KNOWLEDGE-CARDS-12-CN-CORE.md"
TWELFTH_DIGEST = "2363706d11c2180964caa3fe8cc4c8a5142375b1278ab7360b3e5556e9272d9e"
THIRTEENTH_FILENAME = "KNOWLEDGE-CARDS-13-CN-INFO.md"
THIRTEENTH_DIGEST = "68e8c6a38d3be1c0ff6c546b0e9bc963b3716c0dfff39e835743d28ebadad4d4"
FOURTEENTH_FILENAME = "KNOWLEDGE-CARDS-14-CN-VEH-STAT.md"
FOURTEENTH_DIGEST = "bcad2e7a00f78e625efecaf8f3795fa4ae2ee3b7af82681d283348e8f1927750"
FIFTEENTH_FILENAME = "KNOWLEDGE-CARDS-15-CN-INFRA-BT-LOG.md"
FIFTEENTH_DIGEST = "22240ac0dbdcbb65d1e62f223534a7b58a95a61d54138288f5b9337787c071f6"
CN_LEGAL_LABEL = "PRC Copyright Law Article 5(1) official legal-document exclusion"
CN_LEGAL_URL = "https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
EU_REUSE_LABEL = "EUR-Lex legal-document reuse"
EU_REUSE_URL = "https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en"
OGL_URL = "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"


def _rows(section: str, count: int, width: int) -> list[list[str]]:
    rows = [[cell.strip() for cell in line.strip("|").split("|")]
            for line in section.splitlines() if line.startswith("| ")]
    if len(rows) != count + 2 or any(len(r) != width for r in rows):
        raise ValueError("教育卡表结构不符合固定版本")
    return rows[2:]


def _links(text: str) -> list[dict[str, str]]:
    # These are literal links in the hash-pinned local Markdown; never opened.
    return [{"label": label, "url": url}
            for label, url in re.findall(r"\[([^\]]+)\]\((https://[^\s)]+)\)", text)]


def _card(card_id: str, zh: str, en: str, explanation: str, distinction: str,
          scope: str, name_basis: str, license_id: str, attribution: str,
          source: str) -> dict[str, Any]:
    links = _links(source)
    license_links = [link["url"] for link in links if link["url"].startswith("https://creativecommons.org/")
                     and "legalcode" not in link["url"]]
    if license_id == "OGL-UK-3.0":
        license_links = [link["url"] for link in links if link["url"] == OGL_URL]
    if license_id == EU_REUSE_LABEL:
        license_links = [link["url"] for link in links if link["url"] == EU_REUSE_URL]
    if license_id == CN_LEGAL_LABEL:
        license_links = [link["url"] for link in links if link["url"] == CN_LEGAL_URL]
    if len(set(license_links)) != 1:
        raise ValueError("教育卡许可链接缺失或冲突")
    return {"card_id": card_id, "zh_display": zh, "en_original": en,
            "explanation": explanation, "distinction": distinction, "scope": scope,
            "zh_name_basis": name_basis, "source_license": license_id,
            "source_links": links, "license_url": license_links[0], "attribution_and_changes": attribution}


def _read_fixed(filename: str, digest: str, sections: int = 3) -> list[str]:
    # Universal-newline read: same UTF-8/LF pin as the existing metadata example.
    text = Path(__file__).with_name(filename).read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != digest:
        raise ValueError(f"教育知识卡校验失败，请检查随附的 {filename}")
    parts = re.split(r"^## [123]\. .*\n", text, flags=re.M)
    if len(parts) != sections + 1:
        raise ValueError("教育卡章节结构不符合固定版本")
    return parts


def _general_cards(section: str, count: int, credit: str) -> list[dict[str, Any]]:
    cards = []
    for label, explanation, distinction, source in _rows(section, count, 4):
        zh, en = label.split(" · ", 1)
        card_id = re.search(r"\bQ\d+\b", source).group()
        basis = ("中文编辑拟称；来源无中文站点标题" if "中文编辑拟称" in zh
                 else "中文站点标题（非审定译名）")
        if "繁简转换" in distinction:
            basis += "；繁简转换"
        cards.append(_card(card_id, zh, en, explanation, distinction,
                           "一般教育概念；社区结构化数据，非专业审定", basis,
                           "CC0-1.0", credit, source + "\n" + credit))
    return cards


def _research_cards(section: str, count: int, heading: str,
                    keyword_slots: list[tuple[int, int]]) -> list[dict[str, Any]]:
    attribution = section.split(heading, 1)[1].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    if len(source_lines) != 2 or len(keyword_slots) != count:
        raise ValueError("研究卡归属条数错误")
    common = "\n\n".join(part for part in attribution.split("\n\n")
                         if not part.startswith("- "))
    cards = []
    for (label, explanation, distinction), (source_index, keyword_index) in zip(
            _rows(section, count, 3), keyword_slots):
        zh, en = label.split(" · ", 1)
        source = source_lines[source_index]
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        # Fixed document row mapping: keyword order distinguishes cards from
        # the same article. Bare DOI remains a backward-compatible source query.
        card_id = f"{doi}#keyword-{keyword_index}"
        credit = source + "\n\n" + common
        card = _card(card_id, zh, en, explanation, distinction,
                     "论文作者用语/研究背景；非普遍中英对译或规范定义",
                     "原刊中文关键词", "CC-BY-4.0", credit, credit)
        card["source_doi"] = doi
        cards.append(card)
    return cards


def _third_research_cards(section: str) -> list[dict[str, Any]]:
    attribution = section.split("**来源、署名与改动（第2组 CC BY 4.0）：**", 1)[1].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 4 or len(by_doi) != 4:
        raise ValueError("第三组研究卡归属冲突")
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for label, explanation, distinction, source in _rows(section, 11, 4):
        zh, en = label.split(" · ", 1)
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        # Some words are from article text, not keywords. Use the literal English
        # word form slug; never fabricate a keyword index or authorize equivalence.
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or doi not in by_doi:
            raise ValueError("第三组研究卡词形或论文来源未定位")
        if zh.endswith("（中文编辑拟称）"):
            basis = "中文编辑拟称；不是原刊中文或获审定译名"
        elif zh.endswith("（跨来源中文教学名）"):
            basis = "跨来源中文教学名；不是原刊中文或获审定译名"
        else:
            raise ValueError("第三组研究卡中文来源标记缺失")
        credit = by_doi[doi] + "\n\n" + common
        card = _card(f"{doi}#term-{slug}", zh, en, explanation, distinction,
                     "原刊英文词形与研究背景；非普遍中英对译或规范定义", basis,
                     "CC-BY-4.0", credit, credit)
        # Keep Chinese corroboration distinct from article licensing. Links are
        # merely read from the pinned public Markdown and never fetched.
        card["source_doi"] = doi
        card["source_locator"] = source
        card["zh_name_source_links"] = _links(distinction)
        card["zh_name_source_notice"] = "中文词形旁证仅供定位；上游CC BY 4.0许可为原刊材料，不覆盖中文旁证来源。"
        cards.append(card)
    return cards


def _fourth_research_cards(section: str) -> list[dict[str, Any]]:
    # Supplemental evidence after the appendix is not a card and does not revise
    # any earlier collection or get attributed to another paper.
    body = section.split("\n### 既有卡补证（不另计）", 1)[0]
    attribution = body.split("**来源、署名与改动（第2组 CC BY 4.0）：**", 1)[1].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 10 or len(by_doi) != 10:
        raise ValueError("第四组研究卡归属冲突")
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for label, explanation, distinction, source in _rows(body, 17, 4):
        zh, en = label.split(" · ", 1)
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or doi not in by_doi:
            raise ValueError("第四组研究卡词形或论文来源未定位")
        if zh.endswith("（中文教学限定）"):
            basis = "中文教学限定；同源研究题名/摘要语境，原刊关键词另列，不是原刊独立词头或审定译名"
        elif "同源中英文题名对应" in distinction:
            basis = "同源中英文题名及摘要语境；不是独立关键词或审定译名"
        elif any(marker in distinction for marker in (
                "不是独立关键词的配列", "同源中英文摘要对应", "同源双语摘要")):
            basis = "同源中英文摘要上下文；不是独立词典词头或审定译名"
        elif any(marker in distinction for marker in (
                "同源关键词", "中英文关键词同序", "同一原刊中英文关键词")):
            basis = "原刊同源中英文关键词；仅研究语境，非审定译名"
        else:
            raise ValueError("第四组研究卡中文词形依据缺失")
        credit = by_doi[doi] + "\n\n" + common
        card = _card(f"{doi}#term-{slug}", zh, en, explanation, distinction,
                     "中国原刊中英文词形及研究背景；非普遍中英对译或规范定义",
                     basis, "CC-BY-4.0", credit, credit)
        card["source_doi"] = doi
        card["source_locator"] = source
        cards.append(card)
    return cards


def _gb_cards(section: str) -> list[dict[str, Any]]:
    rows, attribution = section.split("**来源与许可（OGL 3.0）：**", 1)
    credit = attribution.split("\n\n[教育示例]", 1)[0].strip()
    if "© Crown copyright 2026" not in credit:
        raise ValueError("英国来源署名缺失")
    cards = []
    for label, explanation, distinction, source in _rows(rows, 16, 4):
        zh, en = label.split(" · ", 1)
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or not zh.endswith("（中文编辑拟称）"):
            raise ValueError("英国卡词形或中文来源标记缺失")
        expanded = re.search(r"原刊展开词形：([^；]+)", source)
        card = _card(f"GB-ORR-{slug}", zh, en, explanation, distinction,
                     "英国ORR监管/运输市场语境；非审定术语、法律、实际铁路运行或安全依据",
                     "中文编辑拟称；非ORR官方中译或中国大陆审定译名",
                     "OGL-UK-3.0", credit, credit + "\n" + source)
        card["source_region"] = "GB"
        card["source_locator"] = source
        if expanded:
            card["en_source_expansion"] = expanded.group(1)
        cards.append(card)
    if {c["en_original"] for c in cards if "en_source_expansion" in c} != {"CAPEX", "OPEX", "RAB", "PIDD"}:
        raise ValueError("英国卡展开词形缺失或冲突")
    return cards


def _sixth_research_cards(section: str) -> list[dict[str, Any]]:
    body, attribution = section.split("**来源、署名与改动（CC BY 4.0）：**", 1)
    attribution = attribution.split("\n\n[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 9 or len(by_doi) != 9:
        raise ValueError("第六组研究卡归属冲突")
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for label, explanation, distinction, source in _rows(body, 10, 4):
        zh, en = label.split(" · ", 1)
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or doi not in by_doi:
            raise ValueError("第六组研究卡词形或论文来源未定位")
        original = re.search(r"原刊中文词形：([^。]+)。", distinction)
        limited = zh.endswith("（中文教学限定）")
        if limited and not original:
            raise ValueError("第六组教学限定原词形缺失")
        zh_original = original.group(1) if original else zh
        basis = ("中文教学限定；保留原刊中文词形，非原刊独立词头或审定译名"
                 if limited else "原刊同源中英文关键词；仅研究语境，非审定译名")
        if "英文范围较宽" in distinction:
            basis += "；英文原词形范围宽泛，非标准等义翻译"
        credit = by_doi[doi] + "\n\n" + common
        card = _card(f"{doi}#term-{slug}", zh, en, explanation, distinction,
                     "中国原刊铁路与城市公共交通、文化或政策研究；以各卡实际语境为限，非国铁规范、现行政策或操作依据",
                     basis, "CC-BY-4.0", credit, credit)
        card["source_doi"] = doi
        card["source_locator"] = source
        card["zh_source_original"] = zh_original
        cards.append(card)
    if len({c["source_doi"] for c in cards}) != 9:
        raise ValueError("第六组研究卡论文数量错误")
    return cards


def _seventh_research_cards(section: str) -> list[dict[str, Any]]:
    body, attribution = section.split("**来源、署名与改动（CC BY 4.0）：**", 1)
    attribution = attribution.split("\n\n[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 11 or len(by_doi) != 11:
        raise ValueError("第七组研究卡归属冲突")
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for label, explanation, distinction, source in _rows(body, 14, 4):
        zh, en = label.split(" · ", 1)
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or doi not in by_doi:
            raise ValueError("第七组研究卡词形或论文来源未定位")
        original = re.search(r"原刊中文词形：([^。]+)。", distinction)
        limited = zh.endswith("（中文教学限定）")
        if limited and not original:
            raise ValueError("第七组教学限定原词形缺失")
        if limited:
            basis = "中文教学限定；保留原刊中文词形，非原刊独立词头或审定译名"
        elif "正文括号明确双语" in source:
            basis = "原刊正文明确双语；仅研究语境，非审定译名"
        elif "题名" in source:
            basis = "原刊同源中英文题名或关键词；仅研究语境，非审定译名"
        elif "关键词" in source:
            basis = "原刊同源中英文关键词；仅研究语境，非审定译名"
        else:
            raise ValueError("第七组研究卡中文词形依据缺失")
        scope = "中国原刊铁路或城市轨道交通研究；限各卡实际语境，非国铁规范、设计、运行或现场安全依据"
        if "城轨研究语境" in distinction or "城轨" in distinction or "城市轨道交通" in zh or "城轨" in explanation:
            scope += "；城轨研究语境"
        credit = by_doi[doi] + "\n\n" + common
        card = _card(f"{doi}#term-{slug}", zh, en, explanation, distinction, scope,
                     basis, "CC-BY-4.0", credit, credit)
        card["source_doi"] = doi
        card["source_locator"] = source
        card["zh_source_original"] = original.group(1) if original else zh
        # Only explicitly parenthesized original acronym and full form are
        # additional exact lookups, not inferred abbreviations or synonyms.
        abbreviation = re.fullmatch(r"(.+) \(([A-Z]+)\)", en)
        if abbreviation:
            card["en_source_expansion"] = abbreviation.group(1)
            card["en_source_abbreviation"] = abbreviation.group(2)
        cards.append(card)
    if len({c["source_doi"] for c in cards}) != 11:
        raise ValueError("第七组研究卡论文数量错误")
    if {c["en_source_abbreviation"] for c in cards if "en_source_abbreviation" in c} != {"ATS", "AFC"}:
        raise ValueError("第七组原刊明确缩写错误")
    return cards


def _eu_cards(document: str) -> list[dict[str, Any]]:
    body, attribution = document.split("**原始来源与再利用说明：**", 1)
    attribution = attribution.split("\n\n[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    if len(source_lines) != 2:
        raise ValueError("欧盟原始文书归属数量错误")
    by_prefix = {}
    for prefix, celex in (("EU-2021-782-3-", "32021R0782"),
                          ("EU-2018-643-3-1-", "32018R0643")):
        matching = [line for line in source_lines if f"CELEX {celex}" in line]
        if len(matching) != 1:
            raise ValueError("欧盟原始文书归属冲突")
        by_prefix[prefix] = matching[0]
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for card_id, label, explanation, distinction, source in _rows(body, 14, 5):
        zh, en = label.split(" · ", 1)
        matching = [prefix for prefix in by_prefix if card_id.startswith(prefix)]
        if len(matching) != 1 or not zh.endswith("（中文编辑拟称）"):
            raise ValueError("欧盟卡编号或中文来源标记错误")
        prefix = matching[0]
        item = card_id.removeprefix(prefix)
        locator = (f"Article 3({item})," if prefix == "EU-2021-782-3-"
                   else f"Article 3(1), point ({item}),")
        if not item.isdecimal() or not source.startswith("[" + locator):
            raise ValueError("欧盟卡原始条款定位错误")
        credit = by_prefix[prefix] + "\n\n" + common
        context = ("原始2021年欧盟客运法律文书" if prefix == "EU-2021-782-3-"
                   else "原始2018年欧盟铁路统计法律文书")
        card = _card(card_id, zh, en, explanation, distinction,
                     context + "；仅一般教育识读，非中国审定术语、现行法律意见、权利或运行合规依据",
                     "中文编辑拟称；非欧盟官方中译或中国审定术语",
                     EU_REUSE_LABEL, credit, credit + "\n" + source)
        card["source_region"] = "EU"
        card["source_locator"] = source
        cards.append(card)
    if sum(c["card_id"].startswith("EU-2021-782-3-") for c in cards) != 10:
        raise ValueError("欧盟文书卡数量错误")
    return cards


def _eu_governance_cards(document: str) -> list[dict[str, Any]]:
    body, attribution = document.split("**原始来源与再利用说明：**", 1)
    attribution = attribution.split("\n\n[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    if len(source_lines) != 2:
        raise ValueError("欧盟治理原始文书归属数量错误")
    by_prefix = {}
    for prefix, celex in (("EU-2012-34-3-", "32012L0034"),
                          ("EU-2007-1370-2-", "32007R1370")):
        matching = [line for line in source_lines if f"CELEX {celex}" in line]
        if len(matching) != 1:
            raise ValueError("欧盟治理原始文书归属冲突")
        by_prefix[prefix] = matching[0]
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for card_id, label, explanation, distinction, source in _rows(body, 20, 5):
        zh, en = label.split(" · ", 1)
        matching = [prefix for prefix in by_prefix if card_id.startswith(prefix)]
        if len(matching) != 1 or not zh.endswith("（中文编辑拟称）"):
            raise ValueError("欧盟治理卡编号或中文来源标记错误")
        prefix = matching[0]
        item = card_id.removeprefix(prefix)
        market = prefix == "EU-2012-34-3-"
        locator = f"Article {3 if market else 2}({item}),"
        if (not (item.isdecimal() if market else re.fullmatch(r"[a-z]", item))
                or not source.startswith("[" + locator)):
            raise ValueError("欧盟治理卡原始条款定位错误")
        context = ("原始2012年欧盟铁路市场法律文书" if market else
                   "原始2007年欧盟公共客运治理法律文书；涉及铁路、其他轨道及道路公共客运，非铁路专属")
        credit = by_prefix[prefix] + "\n\n" + common
        card = _card(card_id, zh, en, explanation, distinction,
                     context + "；仅一般教育识读，非中国审定术语、现行法律意见、权利或运行合规依据",
                     "中文编辑拟称；非欧盟官方中译或中国审定术语",
                     EU_REUSE_LABEL, credit, credit + "\n" + source)
        card["source_region"] = "EU"
        card["source_locator"] = source
        cards.append(card)
    if sum(c["card_id"].startswith("EU-2012-34-3-") for c in cards) != 10:
        raise ValueError("欧盟治理文书卡数量错误")
    return cards


def _tenth_research_cards(document: str) -> list[dict[str, Any]]:
    body, attribution = document.split("**来源、署名与改动（CC BY 4.0）：**", 1)
    attribution = attribution.split("\n\n[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 11 or len(by_doi) != 11:
        raise ValueError("第十组研究卡归属冲突")
    common = "\n\n".join(part for part in attribution.split("\n\n") if not part.startswith("- "))
    cards = []
    for label, explanation, distinction, source in _rows(body, 17, 4):
        zh, en = label.split(" · ", 1)
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        slug = re.sub(r"[^a-z0-9]+", "-", en.casefold()).strip("-")
        if not slug or doi not in by_doi:
            raise ValueError("第十组研究卡词形或论文来源未定位")
        original = re.search(r"原刊中文词形：([^。]+)。", distinction)
        limited = zh.endswith("（中文教学限定）")
        editorial = zh.endswith("（中文编辑拟称）")
        if limited and not original:
            raise ValueError("第十组教学限定原词形缺失")
        if editorial:
            basis = "英文原刊词形；中文编辑拟称，非原刊中文或获审定译名"
        elif limited:
            basis = "中文教学限定；保留原刊中文词形，非原刊独立词头或审定译名"
        elif "题名" in source or "标题" in source:
            basis = "原刊同源中英文题名或关键词/摘要语境；非独立词典词头或审定译名"
        elif "关键词" in source:
            basis = "原刊同源中英文关键词；仅研究语境，非审定译名"
        else:
            raise ValueError("第十组研究卡中文词形依据缺失")
        if "仅作来源定位" in distinction:
            basis += "；英文题名变体仅作来源定位，非检索别名"
        if doi == "10.1007/s40864-017-0058-0":
            context = "中国原刊城际铁路交通可达性研究语境"
        elif doi in {"10.12677/ojtt.2023.122014", "10.12677/mos.2025.149591", "10.12677/ojtt.2026.152027"}:
            context = "中国原刊城市轨道交通或客运服务研究语境"
        else:
            context = "中国原刊铁路运输或物流研究语境"
        credit = by_doi[doi] + "\n\n" + common
        card = _card(f"{doi}#term-{slug}", zh, en, explanation, distinction,
                     context + "；限各卡实际语境，非审定术语、规范定义、实际运营或技术操作依据",
                     basis, "CC-BY-4.0", credit, credit)
        card["source_region"] = "CN"
        card["source_doi"] = doi
        card["source_locator"] = source
        if not editorial:
            card["zh_source_original"] = original.group(1) if original else zh
        cards.append(card)
    if len({c["source_doi"] for c in cards}) != 11:
        raise ValueError("第十组研究卡论文数量错误")
    return cards


def _cn_legal_cards(section: str) -> list[dict[str, Any]]:
    attribution = section.split("**原始正式文书及权利依据：**", 1)[1].split("[教育示例]", 1)[0].strip()
    source_lines = [line for line in attribution.splitlines() if line.startswith("- ")]
    if len(source_lines) != 3:
        raise ValueError("中国正式文书归属数量错误")
    common = next(line for line in attribution.splitlines() if line.startswith("上游来源权利依据："))
    by_url = {_links(line)[0]["url"]: line for line in source_lines}
    if len(by_url) != 3:
        raise ValueError("中国正式文书归属冲突")
    expected_ids = ({f"CN-F-{i:02}" for i in (1, *range(3, 14))}
                    | {f"CN-P-{i:02}" for i in range(1, 13)}
                    | {f"CN-L-{i}" for i in range(1, 5)})
    explicit = {"CN-P-10", *(f"CN-L-{i}" for i in range(1, 5))}
    cards = []
    for cid, zh, en, explanation, distinction, source in _rows(section, 28, 6):
        links = _links(source)
        if en != "—" or cid not in expected_ids or len(links) != 1 or links[0]["url"] not in by_url:
            raise ValueError("中国正式文书词形或原文定位异常")
        expected_ids.remove(cid)
        credit = by_url[links[0]["url"]] + "\n\n" + common
        basis = ("正式文书原中文词形；文书明确概念关系，独立教育简释" if cid in explicit
                 else "正式文书实际中文词形；独立教育简释，非声称法条定义")
        scope = ("中国大陆正式铁路法律文书原公布版本语境；仅一般教育，非审定术语、现行权益、法律意见或办理操作依据")
        card = _card(cid, zh, "", explanation, distinction, scope, basis,
                     CN_LEGAL_LABEL, credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["en_verification_status"] = "UNVERIFIED_OFFICIAL_ENGLISH"
        card["concept_evidence"] = "EXPLICIT_DOCUMENT_CONCEPT_RELATION" if cid in explicit else "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        cards.append(card)
    if expected_ids:
        raise ValueError("中国正式文书卡编号缺失")
    return cards


def _cn_core_cards(section: str) -> list[dict[str, Any]]:
    table, attribution = section.split("## 原刊、署名与许可", 1)
    attributed, _scope_note = attribution.split("## 识读范围", 1)
    source_lines = [line for line in attributed.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line
              for line in source_lines}
    if len(source_lines) != 7 or len(by_doi) != 7:
        raise ValueError("第十二组原刊归属缺失或冲突")
    common = "\n\n".join(part.strip() for part in attributed.split("\n\n")
                           if part.strip() and not part.strip().startswith("- "))
    expected = {f"CN-CORE-{i:02}" for i in range(1, 15)}
    missing = {"CN-CORE-04", "CN-CORE-05", "CN-CORE-06", "CN-CORE-14"}
    cards = []
    for cid, zh, en, explanation, distinction, source in _rows(table, 14, 6):
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        if cid not in expected or doi not in by_doi or (en == "—") != (cid in missing):
            raise ValueError("第十二组编号、英文核验状态或原刊定位异常")
        expected.remove(cid)
        credit = by_doi[doi] + "\n\n" + common
        verified = en != "—"
        basis = ("原刊实际中文词形；同源原刊研究英文词形，非官方译名" if verified
                 else "原刊实际中文词形；未核独立同源英文，不推断译名")
        scope = ("中国原刊铁路、城市轨道交通及交通统计研究语境；仅一般教育，非审定术语、官方译名、运行安全、工程施工、维修或统计合规依据")
        card = _card(cid, zh, en if verified else "", explanation, distinction, scope, basis,
                     "CC-BY-4.0", credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        # Source provenance only; do not broaden the older DOI index.
        card["source_publication_doi"] = doi
        card["en_verification_status"] = ("SOURCE_RESEARCH_WORD_FORM" if verified
                                         else "UNVERIFIED_RESEARCH_ENGLISH")
        cards.append(card)
    if expected:
        raise ValueError("第十二组卡编号缺失")
    return cards


def _cn_info_cards(section: str) -> list[dict[str, Any]]:
    research, legal = section.split("## 二、中国大陆正式部门规章中文词形", 1)
    research_table, research_credit = research.split("### 原刊、署名与许可", 1)
    legal_table, legal_credit = legal.split("### 正式部门规章出处与独立权利说明", 1)
    legal_credit = legal_credit.split("## 识读范围", 1)[0].strip()
    research_lines = [line for line in research_credit.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line for line in research_lines}
    research_common = "\n\n".join(part.strip() for part in research_credit.split("\n\n")
                                   if part.strip() and not part.strip().startswith("- "))
    legal_lines = [line for line in legal_credit.splitlines() if line.startswith("- ")]
    primary = {_links(line)[0]["url"]: line for line in legal_lines if not line.startswith("- 词形交叉旁证")}
    secondary = {_links(line)[0]["url"]: line for line in legal_lines if line.startswith("- 词形交叉旁证")}
    legal_common = next(line for line in legal_credit.splitlines() if line.startswith("根据最高人民法院"))
    if len(research_lines) != 2 or len(by_doi) != 2 or len(primary) != 4 or len(secondary) != 1:
        raise ValueError("第十三组原刊或法律文书归属错误")
    cards = []
    expected = {f"CN-INFO-{i:02}" for i in range(1, 11)}
    for cid, zh, en, explanation, distinction, source in _rows(research_table, 4, 6):
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        if cid not in expected or cid > "CN-INFO-04" or doi not in by_doi or (en == "—") != (cid == "CN-INFO-03"):
            raise ValueError("第十三组研究词形或来源错误")
        expected.remove(cid)
        credit = by_doi[doi] + "\n\n" + research_common
        scope = ("中国原刊城市轨道交通通信和信息服务研究语境" if cid != "CN-INFO-04" else
                 "中国原刊中瑞铁路车站比较研究中的公共旅客信息传播语境")
        scope += "；仅一般教育，非审定术语、官方译名、技术配置或运营操作依据"
        basis = "原刊实际中文词形；" + ("中文教学限定，泛称原词仅定位" if "中文教学限定" in zh else "原词或原刊正文全称")
        card = _card(cid, zh, "" if en == "—" else en, explanation, distinction, scope, basis,
                     "CC-BY-4.0", credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["source_publication_doi"] = doi
        # The original generic words remain provenance, not indexed aliases.
        card["zh_source_word_forms"] = re.search(r"原刊中文词形：([^。]+)", distinction).group(1)
        card["en_verification_status"] = "UNVERIFIED_RESEARCH_ENGLISH" if en == "—" else "SOURCE_RESEARCH_WORD_FORM"
        side = [link for link in _links(source) if not link["url"].startswith("https://doi.org/")]
        if side:
            card["source_context_links"] = side
            card["source_context_notice"] = "2018年正式文书同词旁证；原刊CC BY许可不覆盖旁证，不判断现行效力或同义。"
        cards.append(card)
    for cid, zh, en, explanation, distinction, source in _rows(legal_table, 6, 6):
        links = _links(source)
        if cid not in expected or cid < "CN-INFO-05" or en != "—" or not links or links[0]["url"] not in primary:
            raise ValueError("第十三组正式部门规章词形或定位错误")
        expected.remove(cid)
        side = links[1:]
        if any(link["url"] not in secondary for link in side):
            raise ValueError("第十三组后续版本旁证归属错误")
        credit = primary[links[0]["url"]] + "\n\n" + "\n\n".join(secondary[link["url"]] for link in side)
        credit += "\n\n" + legal_common
        card = _card(cid, zh, "", explanation, distinction,
                     "中国大陆正式部门规章原公布版本语境；仅一般教育，非审定术语、现行法律意见、实际服务承诺或操作依据",
                     "正式文书实际中文词形；独立教育简释，不声称法条定义", CN_LEGAL_LABEL, credit,
                     source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["en_verification_status"] = "UNVERIFIED_OFFICIAL_ENGLISH"
        card["concept_evidence"] = "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        if side:
            card["source_context_links"] = side
            card["source_context_notice"] = "2026年第18号同词旁证，不判断现行效力、义务或责任。"
        cards.append(card)
    if expected:
        raise ValueError("第十三组卡编号缺失")
    return cards


def _cn_vehicle_stat_cards(section: str) -> list[dict[str, Any]]:
    research, legal = section.split("## 二、中国大陆正式法律文书中文词形", 1)
    research_table, research_credit = research.split("### 原刊、署名与许可", 1)
    legal_table, legal_credit = legal.split("### 正式法律文书出处与独立权利说明", 1)
    legal_credit = legal_credit.split("## 识读范围", 1)[0].strip()
    research_lines = [line for line in research_credit.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line for line in research_lines}
    research_common = "\n\n".join(part.strip() for part in research_credit.split("\n\n")
                                  if part.strip() and not part.strip().startswith("- "))
    legal_lines = [line for line in legal_credit.splitlines() if line.startswith("- ")]
    legal_common = next(line for line in legal_credit.splitlines() if line.startswith("根据最高人民法院"))
    if len(research_lines) != 8 or len(by_doi) != 8 or len(legal_lines) != 3:
        raise ValueError("第十四组原刊或正式文书归属错误")
    primary = {link["url"]: line for line in legal_lines for link in _links(line)}
    pdf = "https://www.nra.gov.cn/xxgk/gkml/ztjg/gfzd/gfxw/202204/P020220405516454631333.pdf"
    research_ids = {f"CN-VEH-{i:02}" for i in range(1, 6)} | {"CN-STAT-01", "CN-STAT-02", "CN-TRACK-01", "CN-TRACK-02"}
    legal_ids = {f"CN-VEH-{i:02}" for i in range(6, 10)} | {f"CN-STAT-{i:02}" for i in range(3, 9)}
    legal_locator = {
        "CN-VEH-06": "https://xxgk.mot.gov.cn/2020/gz/202112/t20211223_3632653.html",
        **{f"CN-VEH-{i:02}": "https://xxgk.mot.gov.cn/2020/gz/202408/t20240821_4150792.html" for i in range(7, 10)},
        **{f"CN-STAT-{i:02}": pdf + f"#page={page}" for i, page in ((3,20),(4,21),(5,21),(6,11),(7,21),(8,30))},
    }
    cards = []
    for cid, zh, en, explanation, distinction, source in _rows(research_table, 9, 6):
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        if cid not in research_ids or doi not in by_doi or (en == "—") != (cid == "CN-VEH-03"):
            raise ValueError("第十四组研究词形或来源错误")
        research_ids.remove(cid)
        credit = by_doi[doi] + "\n\n" + research_common
        scope = "中国原刊铁路及城轨车辆、铁路运输统计或轨道基础研究语境；仅一般教育，非审定术语、官方译名、工程、运行安全或统计合规依据"
        basis = "原刊实际中文词形；" + ("中文教学限定，泛称原词仅定位" if "中文教学限定" in zh else "原刊中文词形")
        card = _card(cid, zh, "" if en == "—" else en, explanation, distinction, scope, basis,
                     "CC-BY-4.0", credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["source_publication_doi"] = doi
        card["zh_source_word_forms"] = re.search(r"原刊中文词形：([^。]+)", distinction).group(1)
        card["en_verification_status"] = "UNVERIFIED_RESEARCH_ENGLISH" if en == "—" else "SOURCE_RESEARCH_WORD_FORM"
        cards.append(card)
    for cid, zh, en, explanation, distinction, source in _rows(legal_table, 10, 6):
        links = _links(source)
        if cid not in legal_ids or en != "—" or not links or links[0]["url"] != legal_locator[cid]:
            raise ValueError("第十四组正式文书词形或定位错误")
        legal_ids.remove(cid)
        side = links[1:]
        if side and (cid != "CN-VEH-06" or [link["url"] for link in side] != [pdf + "#page=30"]):
            raise ValueError("第十四组旁证归属错误")
        credit = primary[links[0]["url"].split("#page=")[0]]
        if side:
            credit += "\n\n" + primary[pdf]
        credit += "\n\n" + legal_common
        card = _card(cid, zh, "", explanation, distinction,
                     "中国大陆正式法律文书原公布版本语境；仅一般教育，非审定术语、现行法律意见、资格、统计合规或操作依据",
                     "正式文书实际中文词形；独立教育简释，不声称法条定义", CN_LEGAL_LABEL,
                     credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["en_verification_status"] = "UNVERIFIED_OFFICIAL_ENGLISH"
        card["concept_evidence"] = "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        if side:
            card["source_context_links"] = side
            card["source_context_notice"] = "国铁综〔2019〕4号同词旁证，不判断现行效力、义务或责任。"
        cards.append(card)
    if research_ids or legal_ids:
        raise ValueError("第十四组卡编号缺失")
    return cards


def _cn_infra_bridge_logistics_cards(section: str) -> list[dict[str, Any]]:
    research, legal = section.split("## 二、中国大陆正式法律文书中文词形", 1)
    research_table, research_credit = research.split("### 原刊、署名与许可", 1)
    legal_table, legal_credit = legal.split("### 正式法律文书出处与独立权利说明", 1)
    legal_credit = legal_credit.split("## 识读范围", 1)[0].strip()
    research_lines = [line for line in research_credit.splitlines() if line.startswith("- ")]
    by_doi = {re.search(r"https://doi.org/([^\s)]+)", line).group(1): line for line in research_lines}
    research_common = "\n\n".join(part.strip() for part in research_credit.split("\n\n")
                                  if part.strip() and not part.strip().startswith("- "))
    legal_lines = [line for line in legal_credit.splitlines() if line.startswith("- ")]
    legal_common = next(line for line in legal_credit.splitlines() if line.startswith("根据最高人民法院"))
    if len(research_lines) != 13 or len(by_doi) != 13 or len(legal_lines) != 6:
        raise ValueError("第十五组原刊或正式文书归属错误")
    primary = {link["url"]: line for line in legal_lines for link in _links(line)}
    research_ids = {"CN-INFRA-07", "CN-INFRA-08"} | {f"CN-BT-{i:02}" for i in range(1,12)}
    legal_ids = {f"CN-INFRA-{i:02}" for i in range(1,7)} | {f"CN-LOG-{i:02}" for i in range(1,6)}
    legal_locator = {
        "CN-INFRA-01": "https://www.moj.gov.cn/pub/sfbgw/flfggz/flfggzbmgz/200801/t20080114_144478.html",
        **{f"CN-INFRA-{i:02}": "https://source.nra.gov.cn/xxgk/gkml/ztjg/gfzd/fl/202111/t20211111_261214.shtml" for i in (2,3)},
        **{f"CN-INFRA-{i:02}": "https://xzfg.moj.gov.cn/front/law/detail?LawID=364" for i in (4,5,6)},
        **{f"CN-LOG-{i:02}": "https://xxgk.mot.gov.cn/jigou/fgs/202602/t20260226_4200973.html" for i in range(1,5)},
        "CN-LOG-05": "https://xxgk.mot.gov.cn/jigou/zhghs/202201/t20220119_3637245.html",
    }
    side_url = "https://www.mee.gov.cn/zcwj/zyygwj/202411/t20241128_1097450.shtml"
    cards = []
    for cid, zh, en, explanation, distinction, source in _rows(research_table, 13, 6):
        doi = re.search(r"https://doi.org/([^\s)]+)", source).group(1)
        if cid not in research_ids or doi not in by_doi or en == "—":
            raise ValueError("第十五组研究词形或来源错误")
        research_ids.remove(cid)
        credit = by_doi[doi] + "\n\n" + research_common
        scope = "中国原刊铁路工务及铁路或通用土木桥隧研究语境；仅一般教育，非审定术语、官方译名、工程、运行安全或统计合规依据"
        basis = "原刊实际中文词形；" + ("中文教学限定，泛称原词仅定位" if "中文教学限定" in zh else "原刊中文词形")
        card = _card(cid, zh, "" if en == "—" else en, explanation, distinction, scope, basis,
                     "CC-BY-4.0", credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["source_publication_doi"] = doi
        card["zh_source_word_forms"] = re.search(r"原刊中文词形：([^。]+)", distinction).group(1)
        card["en_verification_status"] = "UNVERIFIED_RESEARCH_ENGLISH" if en == "—" else "SOURCE_RESEARCH_WORD_FORM"
        cards.append(card)
    for cid, zh, en, explanation, distinction, source in _rows(legal_table, 11, 6):
        links = _links(source)
        if cid not in legal_ids or en != "—" or not links or links[0]["url"] != legal_locator[cid]:
            raise ValueError("第十五组正式文书词形或定位错误")
        legal_ids.remove(cid)
        side = links[1:]
        if side and (cid != "CN-LOG-05" or [link["url"] for link in side] != [side_url]):
            raise ValueError("第十五组旁证归属错误")
        credit = primary[links[0]["url"]]
        if side:
            credit += "\n\n" + primary[side_url]
        credit += "\n\n" + legal_common
        card = _card(cid, zh, "", explanation, distinction,
                     "中国大陆正式法律文书原公布版本语境；仅一般教育，非审定术语、现行法律意见、资格、统计合规或操作依据",
                     "正式文书实际中文词形；独立教育简释，不声称法条定义", CN_LEGAL_LABEL,
                     credit, source + "\n" + credit)
        card["source_region"] = "CN"
        card["source_locator"] = source
        card["en_verification_status"] = "UNVERIFIED_OFFICIAL_ENGLISH"
        card["concept_evidence"] = "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        if side:
            card["source_context_links"] = side
            card["source_context_notice"] = "2024年中办国办方案同词旁证；不判断现行效力、权利义务或运输业务合规。"
        cards.append(card)
    if research_ids or legal_ids:
        raise ValueError("第十五组卡编号缺失")
    return cards



EXTENDED_FILENAME = "KNOWLEDGE-CARDS-16-EXTENDED.json"
EXTENDED_DIGEST = "bb53252423d77557d651fad70c44d5c5d78aa1f100fbaeb3ba01846b41c076ac"


def _unique_json_pairs(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("新增词卡JSON字段重复")
        obj[k] = v
    return obj


def _extended_cards(filename=EXTENDED_FILENAME, digest=EXTENDED_DIGEST, count=58) -> list[dict[str, Any]]:
    """Strict fixed new records; existing 267 parser and objects remain intact."""
    path = Path(__file__).with_name(filename)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"新增词卡资源缺失或非法文件: {filename}")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"新增词卡资源校验失败: {filename}")
    records = json.loads(raw, object_pairs_hook=_unique_json_pairs)
    if not isinstance(records, list) or len(records) != count:
        raise ValueError("新增词卡数量错误")
    required = {"card_id", "zh_display", "en_original", "explanation", "distinction", "scope",
                 "zh_name_basis", "source_license", "source_links", "license_url", "attribution_and_changes",
                 "source_region", "source_locator", "en_verification_status"}
    allowed = required | {"concept_evidence", "source_publication_doi", "zh_source_word_forms",
                            "source_context_links", "source_context_notice"}
    for card in records:
        if not isinstance(card, dict) or not required <= set(card) <= allowed:
            raise ValueError("新增词卡字段缺失或超出审核范围")
        for k, v in card.items():
            if k not in {"source_links", "source_context_links"} and (not isinstance(v, str) or (not v and k != "en_original")):
                raise ValueError("新增词卡字段值非法")
        for k in ("source_links", "source_context_links"):
            if k not in card:
                continue
            links = card[k]
            if not isinstance(links, list) or not links:
                raise ValueError("新增词卡来源链接空缺")
            for link in links:
                if not isinstance(link, dict) or set(link) != {"label", "url"} or not all(isinstance(v,str) and v for v in link.values()) or not link["url"].startswith("https://"):
                    raise ValueError("新增词卡来源链接非法")
        lic = card["source_license"]
        state = card["en_verification_status"]
        if lic == CN_LEGAL_LABEL:
            if card["en_original"] or state != "UNVERIFIED_OFFICIAL_ENGLISH" or card["license_url"] != CN_LEGAL_URL or "source_publication_doi" in card:
                raise ValueError("新增正式文书词形字段冲突")
        elif lic == "CC-BY-4.0":
            if card["license_url"] != "https://creativecommons.org/licenses/by/4.0/" or "source_publication_doi" not in card:
                raise ValueError("新增学术词形许可或来源字段冲突")
            if state != ("SOURCE_RESEARCH_WORD_FORM" if card["en_original"] else "UNVERIFIED_RESEARCH_ENGLISH"):
                raise ValueError("新增学术英文缺失/证据状态冲突")
        elif lic == "CC0-1.0":
            if not card["en_original"] or state != "SOURCE_COMMUNITY_WORD_FORM" or card["license_url"] != "https://creativecommons.org/publicdomain/zero/1.0/" or "source_publication_doi" in card:
                raise ValueError("新增社区词形许可或证据状态冲突")
        else:
            raise ValueError("新增词卡许可不在审核范围")
    return records



SUPPLEMENT_FILE = "ENGLISH-RESEARCH-EVIDENCE.json"
SUPPLEMENT_SHA = "367c4c1b7bfc2459fe8dd253ff2935418c2a79995f36990a1ea35f3cd1c09b07"
NEW_FILE = "KNOWLEDGE-CARDS-17-EXTENDED.json"
NEW_SHA = "72ec4b254abdd29cfc770a2ee8de62a8ac0c94648488f574128842a1c848c572"

def _research_evidence(cards):
    path = Path(__file__).with_name(SUPPLEMENT_FILE)
    if path.is_symlink() or not path.is_file():
        raise ValueError("研究英文补证资源缺失")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SUPPLEMENT_SHA:
        raise ValueError("研究英文补证校验失败")
    rows = json.loads(raw, object_pairs_hook=_unique_json_pairs)
    if not isinstance(rows, list) or len(rows) != 10:
        raise ValueError("研究英文补证数量错误")
    by_id = {c["card_id"]:c for c in cards}
    seen = set()
    forms = {v.strip().casefold() for c in cards for v in (c["zh_display"], c["en_original"], c["card_id"], c.get("zh_source_original",""), c.get("zh_source_word_forms",""), c.get("en_source_expansion",""), c.get("en_source_abbreviation","")) if v}
    decisions = {"VERIFIED_RESEARCH_KEYWORD", "VERIFIED_RESEARCH_CONTEXTUAL_FORM", "VERIFIED_RESEARCH_TITLE_FRAGMENT"}
    required = {"card_id","zh_display","baseline_en_original","baseline_source_license","independent_research_en","decision","recommended_index","source","scope","changes","notice"}
    src_fields = {"authors","title","journal","published","doi","url","word_form_locator","source_license","license_url","license_locator","rights_holder"}
    for row in rows:
        if not isinstance(row, dict) or set(row) != required:
            raise ValueError("研究英文补证字段错误")
        if any(not isinstance(v,str) or not v.strip() for k,v in row.items() if k not in {"recommended_index","source","baseline_en_original"}):
            raise ValueError("研究英文补证字段空缺")
        card = by_id.get(row["card_id"])
        index = row["recommended_index"]
        source = row["source"]
        if not card or row["card_id"] in seen or card["zh_display"] != row["zh_display"] or card["en_original"] != row["baseline_en_original"] or row["baseline_en_original"] != "" or card["source_license"] != row["baseline_source_license"]:
            raise ValueError("研究英文补证原卡不一致")
        if type(index) is not bool or (index and row["decision"] not in decisions) or (not index and row["decision"] != "RESEARCH_SCOPE_ONLY_DO_NOT_INDEX"):
            raise ValueError("研究英文补证状态错误")
        if not isinstance(source,dict) or set(source)!=src_fields or any(not isinstance(v,str) or not v.strip() for v in source.values()):
            raise ValueError("研究英文补证出处缺失")
        from urllib.parse import urlsplit
        from datetime import date
        if source["source_license"] != "CC-BY-4.0" or source["license_url"] != "https://creativecommons.org/licenses/by/4.0/" or urlsplit(source["url"]).scheme != "https" or urlsplit(source["url"]).netloc != "pdf.hanspub.org" or not source["doi"].startswith("10.12677/"):
            raise ValueError("研究英文补证来源或权利错误")
        date.fromisoformat(source["published"])
        key = row["independent_research_en"].strip().casefold()
        if index and key in forms:
            raise ValueError("研究英文索引与既有词形冲突")
        if index: forms.add(key)
        card["independent_research_english"] = row
        seen.add(row["card_id"])
    if sum(c.get("independent_research_english",{}).get("recommended_index",False) for c in cards)!=8:
        raise ValueError("研究英文索引数量错误")

def research_english_form(card):
    row = card.get("independent_research_english", {})
    return row["independent_research_en"] if row.get("recommended_index") else ""

# Separate community-label evidence. No original-English, source/license or standard association is changed.
COMMUNITY_FILE = "ENGLISH-COMMUNITY-EVIDENCE.json"
COMMUNITY_SHA = "49ecbb9986ab33cd757527fde9c6ebf1104e94bb84cabd47927c8e7a1f585d2c"
COMMUNITY_NOTICE = " 独立社区标签为开放数据词形线索，非铁路标准审定译名，也不等于原卡正式英文。"

def _community_evidence(cards):
    path = Path(__file__).with_name(COMMUNITY_FILE)
    if path.is_symlink() or not path.is_file():
        raise ValueError("社区英文补证资源缺失")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != COMMUNITY_SHA:
        raise ValueError("社区英文补证校验失败")
    rows = json.loads(raw, object_pairs_hook=_unique_json_pairs)
    approved = {
        "CN-PAX-25": ("导盲犬", "guide dog", "Q38782", 2590202147, True),
        "CN-PUBSVC-02": ("服务犬", "service dog", "Q39398", 2588710321, False),
        "CN-PAX-18": ("春运", "Chunyun", "Q3275022", 2582702530, True),
    }
    required = {"card_id", "zh_label", "en_label", "entity", "revision", "source_url", "source_sha256", "source_license", "license_url", "license_locator", "checked_at", "evidence_kind", "notice", "baseline_en_original", "baseline_source_license", "baseline_en_verification_status", "recommended_index"}
    if not isinstance(rows, list) or len(rows) != len(approved):
        raise ValueError("社区英文补证数量错误")
    by_id = {c["card_id"]: c for c in cards}
    seen = set()
    # Every existing exact/navigation key (including academic supplements and editorial names).
    def key(s):
        return " ".join(s.strip().casefold().split())
    forms = set()
    for c in cards:
        bare = c["zh_display"]
        for marker in ("（中文编辑拟称）", "（跨来源中文教学名）", "（中文教学限定）"):
            bare = bare.removesuffix(marker)
        for value in (c["card_id"], c["zh_display"], bare, c["en_original"], c.get("source_doi", ""), c.get("zh_source_original", ""), c.get("zh_source_word_forms", ""), c.get("en_source_expansion", ""), c.get("en_source_abbreviation", ""), c.get("independent_research_english", {}).get("independent_research_en", "")):
            if value:
                forms.add(key(value))
    for row in rows:
        if not isinstance(row, dict) or set(row) != required or any(not isinstance(v,str) or not v.strip() for k,v in row.items() if k not in {"revision", "recommended_index", "baseline_en_original"}):
            raise ValueError("社区英文补证字段错误")
        cid = row["card_id"]
        card = by_id.get(cid)
        if cid not in approved or cid in seen or type(row["revision"]) is not int or type(row["recommended_index"]) is not bool or (row["zh_label"], row["en_label"], row["entity"], row["revision"], row["recommended_index"]) != approved[cid]:
            raise ValueError("社区英文补证卡片、词形或索引状态错误")
        if not card or card["zh_display"] != row["zh_label"] or row["baseline_en_original"] != "" or card["en_original"] != row["baseline_en_original"] or card["source_license"] != row["baseline_source_license"] or card.get("en_verification_status") != row["baseline_en_verification_status"] or "independent_research_english" in card or "independent_community_english" in card:
            raise ValueError("社区英文补证原卡不一致")
        if row["source_url"] != "https://www.wikidata.org/wiki/Special:EntityData/"+row["entity"]+".json" or not re.fullmatch(r"[0-9a-f]{64}",row["source_sha256"]) or row["source_license"] != "CC0-1.0" or row["license_url"] != "https://www.wikidata.org/wiki/Wikidata:Licensing" or row["license_locator"] != "Official policy section, revision 2548950862" or row["checked_at"] != "2026-12-29" or row["evidence_kind"] != "SAME_ENTITY_COMMUNITY_LABELS_NOT_OFFICIAL_TRANSLATION" or "非铁路标准审定译名" not in row["notice"]:
            raise ValueError("社区英文补证来源或权利错误")
        k = key(row["en_label"])
        if k in forms:
            raise ValueError("社区英文词形与既有索引或补证冲突")
        forms.add(k)
        card["independent_community_english"] = row
        seen.add(cid)
    if seen != set(approved):
        raise ValueError("社区英文补证编号错误")

def community_english_form(card):
    row = card.get("independent_community_english", {})
    return row["en_label"] if row.get("recommended_index") else ""

def load_cards() -> list[dict[str, Any]]:
    _, general, research, statistics = _read_fixed(FILENAME, DIGEST)
    _, travel, rail, second_research = _read_fixed(SECOND_FILENAME, SECOND_DIGEST)
    _, third_general, third_research = _read_fixed(THIRD_FILENAME, THIRD_DIGEST, sections=2)
    _, fourth_general, fourth_research = _read_fixed(FOURTH_FILENAME, FOURTH_DIGEST, sections=2)
    general_attribution = general.split("**来源与许可：**", 1)[1].strip()
    cards = _general_cards(general, 7, general_attribution)
    cards += _research_cards(research, 2, "**来源、署名与改动（CC BY 4.0）：**",
                             [(0, 1), (1, 1)])

    stats_body = statistics.split("\n---\n", 1)[0]
    stats_scope, attribution = stats_body.split("**来源、署名与修改（CC BY 3.0 IGO）：**", 1)
    scope = next(line for line in stats_scope.splitlines() if line.startswith("示例为"))
    credit = attribution.strip()
    for zh, en_locator, combined in _rows(stats_scope, 2, 3):
        en, card_id, page = en_locator.rsplit("，", 2)
        # The pinned rows explicitly distinguish the unit from a different indicator.
        sentences = re.split(r"(?<=。)", combined)
        if len(sentences) < 3 or not sentences[-2]:
            raise ValueError("统计单位卡区别字段缺失")
        distinction = sentences[-2]
        explanation = "".join(sentences[:-2])
        card = _card(card_id, zh, en, explanation, distinction, scope,
                     "跨来源中文教学单位名；非国际出版物正式中译",
                     "CC-BY-3.0-IGO", credit, credit)
        card["source_locator"] = f"{card_id}，{page}"
        cards.append(card)
    second_credit = rail.split("**来源与许可（第1–2组）：**", 1)[1].strip()
    cards += _general_cards(travel, 7, second_credit)
    cards += _general_cards(rail, 10, second_credit)
    cards += _research_cards(second_research, 3, "**来源、署名与改动（第3组 CC BY 4.0）：**",
                             [(0, 1), (0, 2), (1, 2)])
    third_credit = third_general.split("**来源与许可（第1组）：**", 1)[1].strip()
    cards += _general_cards(third_general, 14, third_credit)
    cards += _third_research_cards(third_research)
    fourth_credit = fourth_general.split("**来源与许可（第1组）：**", 1)[1].strip()
    cards += _general_cards(fourth_general, 8, fourth_credit)
    cards += _fourth_research_cards(fourth_research)
    _, gb = _read_fixed(FIFTH_FILENAME, FIFTH_DIGEST, sections=1)
    cards += _gb_cards(gb)
    _, sixth = _read_fixed(SIXTH_FILENAME, SIXTH_DIGEST, sections=1)
    cards += _sixth_research_cards(sixth)
    _, seventh = _read_fixed(SEVENTH_FILENAME, SEVENTH_DIGEST, sections=1)
    cards += _seventh_research_cards(seventh)
    eu, = _read_fixed(EIGHTH_FILENAME, EIGHTH_DIGEST, sections=0)
    cards += _eu_cards(eu)
    ninth, = _read_fixed(NINTH_FILENAME, NINTH_DIGEST, sections=0)
    cards += _eu_governance_cards(ninth)
    tenth, = _read_fixed(TENTH_FILENAME, TENTH_DIGEST, sections=0)
    cards += _tenth_research_cards(tenth)
    eleventh, = _read_fixed(ELEVENTH_FILENAME, ELEVENTH_DIGEST, sections=0)
    cards += _cn_legal_cards(eleventh)
    twelfth, = _read_fixed(TWELFTH_FILENAME, TWELFTH_DIGEST, sections=0)
    cards += _cn_core_cards(twelfth)
    thirteenth, = _read_fixed(THIRTEENTH_FILENAME, THIRTEENTH_DIGEST, sections=0)
    cards += _cn_info_cards(thirteenth)
    fourteenth, = _read_fixed(FOURTEENTH_FILENAME, FOURTEENTH_DIGEST, sections=0)
    cards += _cn_vehicle_stat_cards(fourteenth)
    fifteenth, = _read_fixed(FIFTEENTH_FILENAME, FIFTEENTH_DIGEST, sections=0)
    cards += _cn_infra_bridge_logistics_cards(fifteenth)
    if len(cards) != 267 or len({c["card_id"] for c in cards}) != 267:
        raise ValueError("教育知识卡数量或编号错误")
    cards += _extended_cards()
    if len(cards) != 325 or len({c["card_id"] for c in cards}) != 325:
        raise ValueError("全部知识卡数量或编号错误")
    cards += _extended_cards(NEW_FILE,NEW_SHA,38)
    if len(cards)!=363 or len({c["card_id"] for c in cards})!=363:
        raise ValueError("全部知识卡数量或编号错误")
    cards += _extended_cards("KNOWLEDGE-CARDS-18-EXTENDED.json","3f2f794fa63bd966803ffd174530c9b9aab658731380b5d38423e01044f1502e",15)
    if len(cards)!=378 or len({c["card_id"] for c in cards})!=378:
        raise ValueError("全部知识卡数量或编号错误")
    cards += _extended_cards("KNOWLEDGE-CARDS-19-EXTENDED.json","e5b253f8e6c8cdc2c96e70031adc13deda28e59ff61affc613722623d7f2918d",17)
    if len(cards)!=395 or len({c["card_id"] for c in cards})!=395:
        raise ValueError("全部知识卡数量或编号错误")
    cards += _extended_cards("KNOWLEDGE-CARDS-20-EXTENDED.json","e5ee5b3d9171da3015bd3ac089e17baf563924f728c5f40465008f92bdf47c76",16)
    if len(cards)!=411 or len({c["card_id"] for c in cards})!=411:
        raise ValueError("全部知识卡数量或编号错误")
    cards += _extended_cards("KNOWLEDGE-CARDS-21-EXTENDED.json","c02e0a3a9543e353485e96cf942c725988d84773c92bc789bcf22191c3809e1f",5)
    if len(cards)!=416 or len({c["card_id"] for c in cards})!=416:
        raise ValueError("草案卡片数量或编号错误")
    # Preserve historical payloads. Only overlay reviewed provenance fields.
    note_path = Path(__file__).with_name("SOURCE-NOTES-21.json")
    if note_path.is_symlink() or not note_path.is_file():
        raise ValueError("Missing source notes")
    raw_notes = note_path.read_bytes()
    if hashlib.sha256(raw_notes).hexdigest() != "f8eacd0591d1ba69e178d78fe72171cb5d61ef5b450c0a8480f3f2456e904dcd":
        raise ValueError("Source notes digest mismatch")
    notes = json.loads(raw_notes, object_pairs_hook=_unique_json_pairs)
    index = {card["card_id"]: card for card in cards}
    for key, fields in notes.items():
        if not fields.keys() <= {"source_links", "source_locator", "source_context_links",
                                 "source_context_notice", "attribution_and_changes"}:
            raise ValueError("Unexpected provenance field")
        index[key].update(fields)
    # Reviewed explanatory correction; leave the historical resource unchanged.
    # Transport Ministry Order 2022 No. 37, Article 41 (source already on card).
    loss_card = index["CN-SVC3-03"]
    if loss_card["explanation"] != "针对行李运输中出现损失或相关异常情况而形成的一类记录性凭证。":
        raise ValueError("Unexpected prior explanation for CN-SVC3-03")
    loss_card["explanation"] = "针对铁路行李运输中行李受损、遗失或运输延误情形的一类记录性凭证。"
    # 0.1.10 exact expected-value provenance overlay; retain historical bytes.
    overlay = Path(__file__).with_name("SOURCE-NOTES-22.json")
    if overlay.is_symlink() or not overlay.is_file():
        raise ValueError("Missing source notes 22")
    raw = overlay.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "6b18818f62f87ef8eaa6265766b7f7e33a348e4c6ba583349fc10514f1e80ee6":
        raise ValueError("Source notes 22 digest mismatch")
    guards = json.loads(raw, object_pairs_hook=_unique_json_pairs)
    if not isinstance(guards, list) or len(guards) != 11:
        raise ValueError("Unexpected source notes 22 length")
    seen = set()
    for g in guards:
        if set(g) != {"card_id", "field", "expected", "replacement"} or g["field"] != "attribution_and_changes":
            raise ValueError("Unexpected provenance guard")
        key = g["card_id"]
        if key in seen or key not in index or index[key][g["field"]] != g["expected"]:
            raise ValueError("Unexpected prior provenance")
        index[key][g["field"]] = g["replacement"]
        seen.add(key)
    cards += _extended_cards("KNOWLEDGE-CARDS-22-EXTENDED.json", "62bfc9308e946044e7679e3f0e88f11372a93094fff7a8ef779d547680cb20ab", 11)
    cards += _extended_cards("KNOWLEDGE-CARDS-23-EXTENDED.json", "d0f5f4b8ad616dbe5433e423ae403f82b13031b45af6716fe00f19ae89fe97a6", 11)
    cards += _extended_cards("KNOWLEDGE-CARDS-24-EXTENDED.json", "62e9318cbe1da472e7e3465897a1cd5ea801666431268b2ed8db7076425306b6", 4)
    # Private N/O: exact guarded provenance only, after all original overlays.
    notes25 = Path(__file__).with_name("SOURCE-NOTES-25.json")
    if notes25.is_symlink() or not notes25.is_file():
        raise ValueError("Missing source notes 25")
    raw25 = notes25.read_bytes()
    if hashlib.sha256(raw25).hexdigest() != "8ba9fad0ff6a66adb8d833663b0847d29e1948d76e7bdfd65e8fa07ace3cbaba":
        raise ValueError("Source notes 25 digest mismatch")
    guards25 = json.loads(raw25, object_pairs_hook=_unique_json_pairs)
    if not isinstance(guards25, list) or len(guards25) != 6:
        raise ValueError("Unexpected source notes 25 length")
    idx25 = {c["card_id"]: c for c in cards}
    seen25 = set()
    allowed25 = {("CN-STAT4-02", "source_locator"), ("CN-STAT4-02", "attribution_and_changes"),
                  ("CN-STAT3-04", "source_locator"), ("CN-STAT3-04", "attribution_and_changes"),
                  ("CN-STAT3-04", "source_context_links"), ("CN-CORE-14", "attribution_and_changes")}
    for g in guards25:
        if set(g) != {"card_id", "field", "expected", "replacement"}:
            raise ValueError("Unexpected source notes 25 guard")
        k = (g["card_id"], g["field"])
        if k not in allowed25 or k in seen25 or idx25[k[0]][k[1]] != g["expected"]:
            raise ValueError("Unexpected prior source notes 25")
        idx25[k[0]][k[1]] = g["replacement"]
        seen25.add(k)
    if seen25 != allowed25:
        raise ValueError("Incomplete source notes 25")
    cards += _extended_cards("KNOWLEDGE-CARDS-25-EXTENDED.json", "b916117cfab26e4cc2be2a7e8cca5a5a57f2bdff7516d7dd60fc1851956facca", 1)
    cards += _extended_cards("KNOWLEDGE-CARDS-26-EXTENDED.json", "2d1d77d9a63dd0fce8ed6390082fb2f6909600653e23410a1b79a74033ddfdbc", 5)
    cards += _extended_cards("KNOWLEDGE-CARDS-27-EXTENDED.json", "72bb6d7c5f172be99e3638f73e8ad8c41c49711cd033a7188f33bc617c66337f", 1)
    cards += _extended_cards("KNOWLEDGE-CARDS-28-EXTENDED.json", "f32dcd816453be89f6602d920a6562f8902a3d4f16ff1980fc31d63fedbed369", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-29-EXTENDED.json", "4e2cc8058f42c35d34b46c787d9f787ac0ee5d569a82f8e63dd17639eac57948", 5)
    cards += _extended_cards("KNOWLEDGE-CARDS-30-EXTENDED.json", "27bf9551a1c0f8520330e82258a3803c89aef36fbe0d58e6364f882b9d5ddc4c", 2)
    cards += _extended_cards("KNOWLEDGE-CARDS-31-EXTENDED.json", "30618777a4b898d6ac15782c4cd193775eb0f9b2371240996a8ee5c5036b43ac", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-32-EXTENDED.json", "08fee4adc350d61c58d1d7a7476e5c37513792b2e4292923b0c6d95d4c919db8", 1)
    cards += _extended_cards("KNOWLEDGE-CARDS-33-EXTENDED.json", "080234e5429493aea7fa58ddaf5b0947149aa3873c08e0c4fb623f3e1d650175", 1)
    cards += _extended_cards("KNOWLEDGE-CARDS-34-EXTENDED.json", "a3888f4cac0ab3e6022bf1fe733308268065144ae6612cdf5f6abcf96beffce5", 7)
    cards += _extended_cards("KNOWLEDGE-CARDS-35-EXTENDED.json", "270ed52bb31564086327d4f7c99658274ca8ac5b7a3a0bd223076cf060f5d8b1", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-36-EXTENDED.json", "558c6426cb703409d9b048717469a7a8fc9ca9ba63e4f4a64f4a1c5e29348f78", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-37-EXTENDED.json", "a4118dd5ee8c9876e32e345b3f547409eb16823374c1dcf7f642fca6198b8d00", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-38-EXTENDED.json", "e2007caf67460769b8770d054a678e5253dac7052c7e34fa617ecd58a0ee0395", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-39-EXTENDED.json", "fff99bf451b6cbe752dddae5836084f6242752de0262369b408abd83bf40935e", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-40-EXTENDED.json", "70a28acb0a43283a0a2ea1c6372d3eb9046ab72f571dede82026dd490f7f2fbb", 3)
    cards += _extended_cards("KNOWLEDGE-CARDS-41-EXTENDED.json", "b619b5d5377175055c0dab9dc12e57a62135cb413d629edff9c14867a33859a3", 4)
    cards += _extended_cards("KNOWLEDGE-CARDS-42-EXTENDED.json", "30483a49f9bd61fbd029c9385df5fb95a56c8650a3cf27abfea362718abcfb52", 4)
    if len(cards) != 497 or len({c["card_id"] for c in cards}) != 497:
        raise ValueError("Card count or ID mismatch")
    _research_evidence(cards)
    _community_evidence(cards)
    # Reviewed cross-card distinctions. Preserve historical source resources and exact names.
    distinctions = {
        '10.12677/ojtt.2023.122014#term-service-quality': ('不等同于购票用户满意度、某个乘客的感知质量或统一规范等级；不复制评价标准指标和权重。 原刊中文词形：服务质量。', ' 此处“服务质量”仅指该地铁研究的客运语境，不应当作铁路旅客运输服务质量的通用定义。'),
        'CN-PAX-14': ('不等同购票应用或实名制管理。', ' 与“电子发票（铁路电子客票）”的财务凭证语境不同；同一词形在不同来源中不自动等同。'),
        'CN-PAXMETRIC-01': ('与反映旅客数量的发送量、反映综合运输规模的旅客周转量不同；不等同单次铁路旅客行程，也不与货物平均运程混用。不提供统计细则、公式、数值或实际报表要求。', ' 与跨来源研究卡“铁路旅客平均运距”概念相近，但不认定两者的统计口径相同。'),
        '10.3390/su18126037#term-average-transport-distance': ('与统计单位人公里、铁路营业里程不同；各国距离计入范围不必一致。 国家统计局《中国统计年鉴》2012目录表16-10旅客运输平均运距；表正文未核到铁路文本；仅目录词形。[中文词形旁证](https://www.stats.gov.cn/sj/ndsj/2012/left.htm)', ' 与中国正式统计制度词形“旅客平均行程”概念相近，不认定不同来源的统计口径相同。'),
        'CN-CORE-14': ('不同于人公里、客运周转量占比或平均运距；不提供具体统计口径、数据、预测或正式英文。', ' 与正式统计词形“旅客发送量”和“始发旅客人数”有关，但不能仅凭名称认定统计口径一致。'),
    }
    for card in cards:
        if card["card_id"] in distinctions:
            expected, addition = distinctions.pop(card["card_id"])
            if card["distinction"] != expected:
                raise ValueError("Unexpected prior card distinction")
            card["distinction"] += addition
    if distinctions:
        raise ValueError("Missing reviewed card for distinction")
    # Restore article-specific credits without changing historical resources.
    for key, credit in (
        ("CN-HER-01", "© 2019 by the authors. Licensee MDPI, Basel, Switzerland. "),
        ("CN-HER-02", "© 2025 by author(s) and Hans Publishers Inc. "),
    ):
        prior = index[key]["attribution_and_changes"]
        if prior.count("原刊作者及出版方署名，") != 1:
            raise ValueError(f"Unexpected prior attribution for {key}")
        index[key]["attribution_and_changes"] = prior.replace("原刊作者及出版方署名，", credit)
    return cards


def lookup_cards(cards: list[dict[str, Any]], query: str) -> dict[str, Any]:
    if (not isinstance(query, str) or len(query) > 1000 or
            any(unicodedata.category(c).startswith("C") for c in query)):
        return {"status": "INVALID_QUERY", "notice": NOTICE, "items": []}
    key = query.strip().casefold()
    hits = []
    for card in cards:
        # Bare editorial display name is a convenience, not another translation/alias.
        fields = (card["card_id"], card["zh_display"], card["en_original"],
                  card["zh_display"].removesuffix("（中文编辑拟称）").removesuffix("（跨来源中文教学名）").removesuffix("（中文教学限定）"),
                  card.get("source_doi", ""), card.get("en_source_expansion", ""),
                  card.get("zh_source_original", ""), card.get("en_source_abbreviation", ""), research_english_form(card), community_english_form(card))
        if key and any(key == value.casefold() for value in fields):
            hits.append(card)
    notice = NOTICE + (" 同名或同源候选请按唯一卡片编号另查，不自动选择。" if len(hits) > 1 else "")
    if key and any(key == community_english_form(c).casefold() for c in hits):
        notice += COMMUNITY_NOTICE
    if key == "服务质量" and len(hits) == 1 and hits[0]["card_id"] == "10.12677/ojtt.2023.122014#term-service-quality":
        notice += " 原刊词形仅限地铁研究语境；如需铁路旅客运输服务质量，请查完整词名。与你的查询语境不一定相同。"
    return {"status": ("AMBIGUOUS" if len(hits) > 1 else "EDUCATION_CARD" if hits else "NOT_FOUND"),
            "notice": notice,
            "items": hits}


def main():
    parser = argparse.ArgumentParser(description="离线查询铁路术语参考卡", allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--lookup", metavar="QUERY")
    modes.add_argument("--stdio", action="store_true", help="显式启动独立教育知识卡 MCP")
    args = parser.parse_args()
    # CLI JSON is UTF-8 even when redirected under a legacy Windows code page.
    # Do not alter the stdio MCP transport's own encoding.
    if args.lookup is not None:
        configure = getattr(sys.stdout, "reconfigure", None)
        if configure is not None:
            configure(encoding="utf-8", errors="strict")
    cards = load_cards()

    def lookup_education_card(query: str) -> dict[str, Any]:
        """按完整卡片ID、论文DOI、中文教学显示名、正式文书原中文词形、明确原刊中文或英文原词形或明确原刊展开词形/缩写或已核独立研究英文词形或选定独立社区完整英文标签查参考卡（研究、社区补证均非官方审定英译）；不生成解释或推断同义。"""
        return lookup_cards(cards, query)

    if args.lookup is not None:
        result = lookup_education_card(args.lookup)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result["status"] == "INVALID_QUERY":
            raise SystemExit(2)
        return
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    server = FastMCP("RailTerms Education Cards", log_level="WARNING")
    server.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                             openWorldHint=False, idempotentHint=True))(lookup_education_card)
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
