"""Real SDK smoke test for the reference package card corpus. SPDX-License-Identifier: Apache-2.0"""
import asyncio
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
PAYLOAD = Path(__file__).resolve().parents[1] / "railterms_education" / "payload"
sys.path.insert(0, str(PAYLOAD))
from card_demo import load_cards, lookup_cards, NOTICE

SCRIPT = PAYLOAD / "card_demo.py"


async def check():
    cards = load_cards()
    assert len(cards) == len({c["card_id"] for c in cards}) == 497
    assert Counter(c["source_license"] for c in cards) == {
        "CC0-1.0": 53, "CC-BY-4.0": 164, "CC-BY-3.0-IGO": 2, "OGL-UK-3.0": 16, "EUR-Lex legal-document reuse": 34,
        "PRC Copyright Law Article 5(1) official legal-document exclusion": 228}
    assert all(c["explanation"] and c["distinction"] and c["source_links"]
               and c["scope"] and c["zh_name_basis"] and c["attribution_and_changes"] for c in cards)
    # Four later reviewed scopes use explicit negative wording rather than 非/不表示.
    explicit_limits = {
        "CN-ORG-01": "不是官方审定术语或法律、标准定义；不提供具体机构名录、所在地、职责权限、流程、资格认定、法律或业务指导及安全运行依据",
        "CN-ORG-02": "不是官方审定术语或法律、标准定义；不提供具体机构名录、所在地、职责权限、流程、资格认定、法律或业务指导及安全运行依据",
        "CN-ORG-03": "不是官方审定术语或法律、标准定义；不提供具体机构名录、所在地、职责权限、流程、资格认定、法律或业务指导及安全运行依据",
        "CN-ORG-04": "不是官方审定术语或法律、标准定义；不提供具体机构名录、所在地、职责权限、流程、资格认定、法律或业务指导及安全运行依据",
        "CN-PARCELDOC-01": "不据此认定现行票据或正式定义，不作办理服务、法律或业务依据",
        "CN-ECON-04": "不是官方审定术语、统计口径、因果结论、预测、业务、投资、规划、设计、运行或安全依据",
        "CN-ECON-05": "不是官方审定术语、统计口径、因果结论、预测、业务、投资、规划、设计、运行或安全依据",
        "CN-STAT5-02": "不是现行全国统计口径、标准定义、法律意见、实际业务或安全依据",
        "CN-STATIONSVC-01": "不作官方审定术语或译名，不提供实际设施、业务流程、运输安排、运行安全、规划设计或优化方法",
    }
    assert {c["card_id"] for c in cards if "非" not in c["scope"] and "不表示" not in c["scope"]} == set(explicit_limits)
    assert all(explicit_limits[c["card_id"]] in c["scope"] for c in cards if c["card_id"] in explicit_limits)
    by_id = {c["card_id"]: c for c in cards}
    assert "谢明生" in by_id["10.12677/ojtt.2020.93016#keyword-1"]["attribution_and_changes"]
    assert "林锦屏" in by_id["10.12677/sd.2020.101002#keyword-1"]["attribution_and_changes"]
    assert all(c["license_url"].startswith("https://creativecommons.org/") for c in cards[:81])
    gb = cards[81:97]
    expansions = {"CAPEX": "Capital expenditure", "OPEX": "Operating expense",
                  "RAB": "Regulatory asset base", "PIDD": "Passenger information during disruption"}
    assert len(gb) == 16 and all(c["source_region"] == "GB" for c in gb)
    assert {c["en_original"]: c["en_source_expansion"] for c in gb if "en_source_expansion" in c} == expansions
    for card in gb:
        assert card["card_id"].startswith("GB-ORR-")
        assert card["source_license"] == "OGL-UK-3.0"
        assert card["license_url"] == "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"
        assert "© Crown copyright 2026" in card["attribution_and_changes"]
        assert "Contains public sector information licensed under the Open Government Licence v3.0." in card["attribution_and_changes"]
        assert "Office of Rail and Road" in card["attribution_and_changes"]
        assert "原许可不覆盖其他权利人材料" in card["attribution_and_changes"]
        assert any(link["url"] == "https://www.orr.gov.uk/glossary" for link in card["source_links"])
        assert "2026-12-28观察" in card["source_locator"]
        assert "非ORR官方中译" in card["zh_name_basis"] and "中国大陆审定译名" in card["zh_name_basis"]
        assert "英国ORR" in card["scope"] and "安全依据" in card["scope"]
    assert by_id["GB-ORR-failed-to-calls"]["en_original"] == "Failed to calls"
    assert "不常见语法" in by_id["GB-ORR-failed-to-calls"]["distinction"]
    assert "道路条目" in by_id["GB-ORR-opex"]["distinction"]
    research_sources = {
        "10.12677/ojtt.2020.93016": ["空铁联运"],
        "10.12677/ojtt.2020.92010": ["枢纽车站", "客流特征"],
        "10.12677/sd.2020.101002": ["高铁旅游", "交通出行方式"],
    }
    for doi, names in research_sources.items():
        for i, name in enumerate(names, 1):
            card = by_id[f"{doi}#keyword-{i}"]
            assert card["zh_display"] == name and card["source_doi"] == doi
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            # A card's attribution must not include a different paper's DOI.
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in research_sources)
    assert "孙运豪" in by_id["10.12677/ojtt.2020.92010#keyword-2"]["attribution_and_changes"]
    assert "韩雨婕" in by_id["10.12677/sd.2020.101002#keyword-2"]["attribution_and_changes"]
    assert by_id["Q372314"]["zh_display"] == "客货混编列车"
    assert "繁简转换" in by_id["Q420962"]["zh_name_basis"]
    new_research_sources = {
        "10.3390/math12243947": ["railway-freight-transportation", "customer-segmentation", "rail-freight-product"],
        "10.3390/logistics5010011": ["multimodal-transport", "supply-chain", "transport-cost"],
        "10.3390/logistics10070145": ["road-to-rail-modal-shift", "door-to-door-service", "cargo-tracking"],
        "10.3390/su18126037": ["average-transport-distance", "modal-share"],
    }
    authors = {
        "10.3390/math12243947": "Weiya Chen",
        "10.3390/logistics5010011": "Anthony K. C. Beresford",
        "10.3390/logistics10070145": "Tawinan Simajaruk",
        "10.3390/su18126037": "Frantisek Brumercik",
    }
    third_research = []
    for doi, slugs in new_research_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            third_research.append(card)
            assert card["source_doi"] == doi and doi in card["source_locator"]
            assert authors[doi] in card["attribution_and_changes"]
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in list(research_sources) + list(new_research_sources))
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            assert all(link not in card["source_links"] for link in card["zh_name_source_links"])
            assert "不是原刊中文" in card["zh_name_basis"]
            assert "不覆盖中文旁证来源" in card["zh_name_source_notice"]
            if "跨来源中文教学名" in card["zh_display"]:
                assert "跨来源中文教学名" in card["zh_name_basis"] and card["zh_name_source_links"]
            else:
                assert "中文编辑拟称" in card["zh_name_basis"]
    assert sum("跨来源中文教学名" in c["zh_display"] for c in third_research) == 7
    assert sum("中文编辑拟称" in c["zh_display"] for c in third_research) == 4
    assert "中文编辑拟称" in by_id["Q687656"]["zh_display"]
    assert "繁简转换" in by_id["Q884259"]["zh_name_basis"]
    assert "繁简转换" in by_id["Q55488"]["zh_name_basis"]
    fourth_research_sources = {
        "10.12677/ojtt.2022.116046": ["double-block-ballastless-track", "subgrade"],
        "10.12677/met.2023.123033": ["bogie", "bogie-frame"],
        "10.12677/hjce.2025.1411279": ["lining-structure"],
        "10.12677/ojtt.2014.34013": ["comprehensive-transportation-system", "integrated-transport-channel"],
        "10.12677/mm.2020.101005": ["high-speed-rail-express"],
        "10.12677/ojtt.2022.111001": ["freight-e-commerce"],
        "10.12677/ojtt.2021.105035": ["rail-friendly-cargo"],
        "10.12677/ojtt.2026.154039": ["smart-passenger-station", "digital-intelligent-service-blueprint"],
        "10.12677/sd.2023.135160": ["user-satisfaction", "perceived-quality", "user-expectations", "perceived-value"],
        "10.12677/mse.2019.83026": ["demand-oriented"],
    }
    fourth_authors = dict(zip(fourth_research_sources, (
        "周小帆", "李方", "韩宗芳", "张晓利", "邢泽邦", "陈大为", "姚竹",
        "侯习洪", "严金淼", "刘俊")))
    all_dois = list(research_sources) + list(new_research_sources) + list(fourth_research_sources)
    for doi, slugs in fourth_research_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            assert card["source_doi"] == doi and doi in card["source_locator"]
            assert fourth_authors[doi] in card["attribution_and_changes"]
            assert all(other == doi or other not in card["attribution_and_changes"] for other in all_dois)
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            assert "既有卡补证" not in card["attribution_and_changes"]
            assert "Promoting Railway Instead of Road Transport" not in card["attribution_and_changes"]
    assert "摘要上下文" in by_id["10.12677/ojtt.2022.116046#term-subgrade"]["zh_name_basis"]
    assert "题名及摘要" in by_id["10.12677/met.2023.123033#term-bogie-frame"]["zh_name_basis"]
    assert "关键词" in by_id["10.12677/hjce.2025.1411279#term-lining-structure"]["zh_name_basis"]
    sat = by_id["10.12677/sd.2023.135160#term-user-satisfaction"]
    assert "中文教学限定" in sat["zh_display"] and "关键词另列" in sat["zh_name_basis"]
    assert "Satisfaction" in sat["distinction"] and sat["en_original"] == "User Satisfaction"
    assert all("中文编辑拟称" in by_id[qid]["zh_name_basis"] for qid in ("Q15079401", "Q1771137", "Q1311958"))
    assert all("繁简转换" in by_id[qid]["zh_name_basis"] for qid in ("Q633423", "Q1280719", "Q728937"))
    sixth_sources = {
        "10.12677/design.2023.82058": (["guidance-system"], "张依林"),
        "10.12677/ojtt.2024.131004": (["passenger-flowline", "waiting-capacity"], "苗志鹏"),
        "10.12677/csa.2023.133049": (["barrier-free-facilities"], "王鲸"),
        "10.12677/ar.2026.135295": (["age-friendly-services"], "李汝斌"),
        "10.12677/sea.2023.124058": (["travel-services"], "王峰"),
        "10.12677/ojtt.2026.153030": (["public-transportation-of-railway"], "龚夏琳"),
        "10.12677/ojhs.2023.113030": (["industrial-heritage-protection"], "朱珍贤"),
        "10.12677/ass.2024.134317": (["railway-red-story"], "王雨"),
        "10.12677/sd.2026.164128": (["silver-tourism-train-policy"], "肖瑜溪"),
    }
    sixth = cards[97:107]
    assert len(sixth) == 10
    for doi, (slugs, author) in sixth_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            assert card["source_doi"] == doi and doi in card["source_locator"]
            assert author in card["attribution_and_changes"]
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in all_dois + list(sixth_sources))
            assert card["source_license"] == "CC-BY-4.0"
            assert card["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
            assert "Hans Publishers Inc." in card["attribution_and_changes"]
            assert "第三方材料" in card["attribution_and_changes"]
            assert "非国铁规范" in card["scope"]
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            assert card["zh_source_original"]
    limited = {"10.12677/sea.2023.124058#term-travel-services": "出行服务",
               "10.12677/ojhs.2023.113030#term-industrial-heritage-protection": "工业遗产保护"}
    assert {c["card_id"]: c["zh_source_original"] for c in sixth
            if "中文教学限定" in c["zh_display"]} == limited
    for cid, original in limited.items():
        assert original in by_id[cid]["distinction"] and "非原刊独立词头" in by_id[cid]["zh_name_basis"]
    assert "范围宽泛" in by_id["10.12677/ojtt.2026.153030#term-public-transportation-of-railway"]["zh_name_basis"]
    assert "非国家铁路规范" in by_id["10.12677/csa.2023.133049#term-barrier-free-facilities"]["distinction"]
    assert "非国铁客运规范" in by_id["10.12677/ar.2026.135295#term-age-friendly-services"]["distinction"]
    assert "不说明实时政策" in by_id["10.12677/sd.2026.164128#term-silver-tourism-train-policy"]["distinction"]
    assert "文化教育术语" in by_id["10.12677/ass.2024.134317#term-railway-red-story"]["distinction"]
    seventh_sources = {
        "10.12677/ojtt.2021.105041": (["track-circuit"], "骆晖"),
        "10.12677/csa.2020.1010191": (["interlocking-table"], "方尉宇"),
        "10.12677/ojtt.2021.103021": (["train-control-systems", "balise", "automatic-train-supervision-ats"], "林颖"),
        "10.12677/hjwc.2020.105006": (["wireless-communication-system"], "杨波"),
        "10.12677/aepe.2014.22004": (["traction-power-supply"], "付永鹏"),
        "10.12677/aepe.2016.41001": (["electrified-railway", "power-quality"], "王金浩"),
        "10.12677/dsc.2025.143025": (["pantograph"], "王雨"),
        "10.12677/sea.2025.145095": (["overhead-contact-system-insulator"], "王雷"),
        "10.12677/csa.2021.114094": (["automatic-fare-collection-afc"], "吴华"),
        "10.12677/ojav.2022.102004": (["interior-noise"], "宋雷鸣"),
        "10.12677/ojav.2023.114011": (["aerodynamic-noise"], "辛承华"),
    }
    seventh = cards[107:121]
    assert len(seventh) == 14
    for doi, (slugs, author) in seventh_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            assert card["source_doi"] == doi and doi in card["source_locator"]
            assert author in card["attribution_and_changes"]
            assert all(other == doi or other not in card["attribution_and_changes"]
                       for other in all_dois + list(sixth_sources) + list(seventh_sources))
            assert card["source_license"] == "CC-BY-4.0"
            assert card["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
            assert "Hans Publishers Inc." in card["attribution_and_changes"]
            assert "不能推及其他权利人内容" in card["attribution_and_changes"]
            assert "现场安全依据" in card["scope"]
            assert "印刷页" in card["source_locator"]
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            assert card["zh_source_original"]
    seventh_limited = {
        "10.12677/hjwc.2020.105006#term-wireless-communication-system": "无线通信系统",
        "10.12677/ojav.2022.102004#term-interior-noise": "车内噪声",
        "10.12677/ojav.2023.114011#term-aerodynamic-noise": "气动噪声",
        "10.12677/aepe.2016.41001#term-power-quality": "电能质量",
    }
    assert {c["card_id"]: c["zh_source_original"] for c in seventh
            if "中文教学限定" in c["zh_display"]} == seventh_limited
    for cid, original in seventh_limited.items():
        assert original in by_id[cid]["distinction"] and "非原刊独立词头" in by_id[cid]["zh_name_basis"]
    acronyms = {
        "ATS": ("Automatic Train Supervision", "10.12677/ojtt.2021.103021#term-automatic-train-supervision-ats"),
        "AFC": ("Automatic Fare Collection", "10.12677/csa.2021.114094#term-automatic-fare-collection-afc"),
    }
    assert {c["en_source_abbreviation"]: (c["en_source_expansion"], c["card_id"])
            for c in seventh if "en_source_abbreviation" in c} == acronyms
    for abbr, (full, cid) in acronyms.items():
        assert by_id[cid]["en_original"] == f"{full} ({abbr})"
        assert "城轨研究语境" in by_id[cid]["scope"]
        assert "非国铁规范" in by_id[cid]["scope"]
    assert "CTC" in by_id[acronyms["ATS"][1]]["distinction"]
    assert "非国铁客运信息系统" in by_id[acronyms["AFC"][1]]["distinction"]
    assert "正文明确双语" in by_id["10.12677/ojtt.2021.103021#term-balise"]["zh_name_basis"]
    assert "城轨研究语境" in by_id["10.12677/ojtt.2021.103021#term-train-control-systems"]["scope"]
    assert "非‘铁路专用通信’英译" in by_id["10.12677/hjwc.2020.105006#term-wireless-communication-system"]["distinction"]
    assert "不是铁路专属物理概念" in by_id["10.12677/aepe.2016.41001#term-power-quality"]["distinction"]
    eu = cards[121:135]
    eu_names = {
        "EU-2021-782-3-3": "station manager",
        "EU-2021-782-3-5": "ticket vendor",
        "EU-2021-782-3-6": "transport contract",
        "EU-2021-782-3-8": "reservation",
        "EU-2021-782-3-11": "journey",
        "EU-2021-782-3-12": "domestic rail passenger service",
        "EU-2021-782-3-15": "long-distance rail passenger service",
        "EU-2021-782-3-16": "international rail passenger service",
        "EU-2021-782-3-20": "missed connection",
        "EU-2021-782-3-21": "person with reduced mobility",
        "EU-2018-643-3-1-1": "reporting country",
        "EU-2018-643-3-1-13": "transit",
        "EU-2018-643-3-1-15": "number of passengers",
        "EU-2018-643-3-1-20": "train-km",
    }
    eu_policy = "https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en"
    assert {c["card_id"]: c["en_original"] for c in eu} == eu_names
    for card in eu:
        passenger = card["card_id"].startswith("EU-2021-782")
        assert card["source_region"] == "EU"
        assert card["source_license"] == "EUR-Lex legal-document reuse"
        assert card["license_url"] == eu_policy
        assert "© European Union, 1998–2026" in card["attribution_and_changes"]
        assert "European Parliament and Council" in card["attribution_and_changes"]
        assert "不误标为 CC BY 4.0 或 CC0" in card["attribution_and_changes"]
        assert "第三方材料" in card["attribution_and_changes"]
        assert "不暗示欧盟机构认可" in card["attribution_and_changes"]
        assert "现行法律意见" in card["scope"] and "中国审定术语" in card["scope"]
        assert "中文编辑拟称" in card["zh_display"] and "非欧盟官方中译" in card["zh_name_basis"]
        assert ("原始2021年" if passenger else "原始2018年") in card["scope"]
        assert ("CELEX 32021R0782" if passenger else "CELEX 32018R0643") in card["attribution_and_changes"]
        assert ("CELEX 32018R0643" if passenger else "CELEX 32021R0782") not in card["attribution_and_changes"]
        assert ("OJ L 172" if passenger else "OJ L 112") in card["attribution_and_changes"]
        assert all(link["url"].startswith("https://eur-lex.europa.eu/") for link in card["source_links"])
        assert any(link["url"] == eu_policy for link in card["source_links"])
        assert card["source_locator"].startswith("[Article 3(")
        assert "source_doi" not in card
    assert "不宣称两词普遍同义" in by_id["EU-2021-782-3-21"]["distinction"]
    assert "不判断索赔" in by_id["EU-2021-782-3-20"]["distinction"]
    assert "非" in by_id["EU-2021-782-3-16"]["distinction"]
    assert "人公里" in by_id["EU-2018-643-3-1-20"]["distinction"]
    governance = cards[135:155]
    governance_names = {
        "EU-2012-34-3-2": "infrastructure manager",
        "EU-2012-34-3-4": "international freight service",
        "EU-2012-34-3-6": "urban and suburban services",
        "EU-2012-34-3-7": "regional services",
        "EU-2012-34-3-11": "service facility",
        "EU-2012-34-3-12": "operator of service facility",
        "EU-2012-34-3-13": "cross-border agreement",
        "EU-2012-34-3-14": "licence",
        "EU-2012-34-3-15": "licensing authority",
        "EU-2012-34-3-17": "reasonable profit",
        "EU-2007-1370-2-a": "public passenger transport",
        "EU-2007-1370-2-b": "competent authority",
        "EU-2007-1370-2-c": "competent local authority",
        "EU-2007-1370-2-d": "public service operator",
        "EU-2007-1370-2-e": "public service obligation",
        "EU-2007-1370-2-f": "exclusive right",
        "EU-2007-1370-2-g": "public service compensation",
        "EU-2007-1370-2-i": "public service contract",
        "EU-2007-1370-2-j": "internal operator",
        "EU-2007-1370-2-m": "integrated public passenger transport services",
    }
    assert {c["card_id"]: c["en_original"] for c in governance} == governance_names
    for card in governance:
        market = card["card_id"].startswith("EU-2012-34")
        assert card["source_region"] == "EU" and card["source_license"] == "EUR-Lex legal-document reuse"
        assert card["license_url"] == eu_policy
        assert "© European Union, 1998–2026" in card["attribution_and_changes"]
        assert "European Parliament and Council" in card["attribution_and_changes"]
        assert "不标为 CC BY 4.0 或 CC0" in card["attribution_and_changes"]
        assert "第三方材料" in card["attribution_and_changes"]
        assert "中国审定术语" in card["scope"] and "现行法律意见" in card["scope"]
        assert "中文编辑拟称" in card["zh_display"] and "非欧盟官方中译" in card["zh_name_basis"]
        assert ("原始2012年" if market else "原始2007年") in card["scope"]
        assert ("CELEX 32012L0034" if market else "CELEX 32007R1370") in card["attribution_and_changes"]
        assert ("CELEX 32007R1370" if market else "CELEX 32012L0034") not in card["attribution_and_changes"]
        assert ("OJ L 343" if market else "OJ L 315") in card["attribution_and_changes"]
        if not market:
            assert "非铁路专属" in card["scope"] and "道路公共客运" in card["scope"]
        assert all(link["url"].startswith("https://eur-lex.europa.eu/") for link in card["source_links"])
        assert any(link["url"] == eu_policy for link in card["source_links"])
        assert card["source_locator"].startswith("[Article " + ("3(" if market else "2("))
        assert "source_doi" not in card
    tenth_sources = {
        "10.12677/sa.2025.142048": (["china-europe-railway-express"], "袁颖"),
        "10.12677/mse.2024.132042": (["network-freight", "transportation-organization"], "孙君静"),
        "10.12677/mse.2026.152042": (["sea-rail-intermodal-transport", "empty-container-transportation", "container-sharing"], "冯海文"),
        "10.12677/mos.2025.141110": (["rail-road-intermodal-transportation"], "吴胜迁"),
        "10.12677/mos.2025.141035": (["railway-logistics-center"], "石长峰"),
        "10.12677/mos.2025.141052": (["last-kilometer-distribution", "reverse-logistics"], "季凌慧"),
        "10.3390/su11082383": (["dry-ports", "rail-truck-intermodal-terminal", "container-trains"], "Li Wang"),
        "10.1007/s40864-017-0058-0": (["transportation-accessibility"], "Xiaoshu Cao"),
        "10.12677/ojtt.2023.122014": (["service-quality"], "王晓佳"),
        "10.12677/mos.2025.149591": (["rail-transit-connection"], "董汉宁"),
        "10.12677/ojtt.2026.152027": (["transfer-waiting-time"], "李紫郡"),
    }
    tenth = cards[155:172]
    assert len(tenth) == 17
    for doi, (slugs, author) in tenth_sources.items():
        for slug in slugs:
            card = by_id[f"{doi}#term-{slug}"]
            assert card["source_doi"] == doi and doi in card["source_locator"]
            attribution = card["attribution_and_changes"]
            assert author in attribution
            assert all(other == doi or other not in attribution for other in all_dois + list(sixth_sources) + list(seventh_sources) + list(tenth_sources))
            assert card["source_license"] == "CC-BY-4.0"
            assert card["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
            assert "第三方权利" in attribution
            assert "非正式专业或双语审定" in attribution
            assert card["source_region"] == "CN" and "非审定术语" in card["scope"]
            assert any(link["url"] == f"https://doi.org/{doi}" for link in card["source_links"])
            if doi.startswith("10.12677/"):
                assert "Hans Publishers Inc." in attribution and "©" in attribution
            elif doi.startswith("10.3390/"):
                assert "Licensee MDPI" in attribution and "© 2019" in attribution
                assert "Hans Publishers" not in attribution and "Springer" not in attribution
            else:
                assert "Rights and permissions" in attribution and "2017" in attribution
                assert "Hans Publishers" not in attribution and "MDPI" not in attribution
    tenth_limited = {
        "10.12677/mos.2025.141052#term-last-kilometer-distribution": "最后一公里配送",
        "10.12677/ojtt.2023.122014#term-service-quality": "服务质量",
    }
    assert {c["card_id"]: c["zh_source_original"] for c in tenth if "中文教学限定" in c["zh_display"]} == tenth_limited
    for cid, original in tenth_limited.items():
        assert original in by_id[cid]["distinction"] and "非原刊独立词头" in by_id[cid]["zh_name_basis"]
    editorial = [c for c in tenth if "中文编辑拟称" in c["zh_display"]]
    assert len(editorial) == 4
    assert all("非原刊中文" in c["zh_name_basis"] and "zh_source_original" not in c for c in editorial)
    assert by_id["10.3390/su11082383#term-rail-truck-intermodal-terminal"]["en_original"] == "rail–truck intermodal terminal"
    assert by_id["10.3390/su11082383#term-dry-ports"]["en_original"] == "dry ports"
    empty = by_id["10.12677/mse.2026.152042#term-empty-container-transportation"]
    assert empty["en_original"] == "Empty Container Transportation"
    assert "Empty Container Dispatching" in empty["distinction"] and "非检索别名" in empty["zh_name_basis"]
    assert "en_source_expansion" not in empty and "en_source_abbreviation" not in empty
    official = cards[172:200]
    assert len(official) == 28
    assert all(c["source_region"] == "CN" and c["en_original"] == "" and
               c["en_verification_status"] == "UNVERIFIED_OFFICIAL_ENGLISH" for c in official)
    assert all("en_verification_status" not in c and "concept_evidence" not in c for c in cards[:172])
    assert {c["card_id"] for c in official if c["concept_evidence"] == "EXPLICIT_DOCUMENT_CONCEPT_RELATION"} == {
        "CN-P-10", "CN-L-1", "CN-L-2", "CN-L-3", "CN-L-4"}
    assert sum(c["concept_evidence"] == "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE" for c in official) == 23
    for c in official:
        assert c["license_url"] == "https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
        assert c["source_license"] == "PRC Copyright Law Article 5(1) official legal-document exclusion"
        assert "不是CC0" in c["attribution_and_changes"] and "英文为空" in c["attribution_and_changes"]
        assert not any(k in c for k in ("source_doi", "en_source_expansion", "en_source_abbreviation"))
        if c["card_id"].startswith("CN-F-"):
            title, version = "铁路货物运输规则", "2026年第2号"
        elif c["card_id"].startswith("CN-P-"):
            title, version = "铁路旅客运输规程", "2022年第37号"
        else:
            title, version = "中华人民共和国铁路法", "2015年4月24日"
        assert title in c["attribution_and_changes"] and version in c["attribution_and_changes"]
        assert "第" in c["source_locator"] and "条" in c["source_locator"]
        assert len({x["url"] for x in c["source_links"]}) == 2
    core = cards[200:214]
    assert len(core) == 14
    missing = {"CN-CORE-04", "CN-CORE-05", "CN-CORE-06", "CN-CORE-14"}
    assert {c["card_id"] for c in core if not c["en_original"]} == missing
    core_sources = {
        "10.12677/ojtt.2017.64016": "曹亚博", "10.12677/ojtt.2022.116046": "周小帆",
        "10.12677/hjce.2015.41004": "刘黎", "10.12677/hjce.2026.154083": "吴众尧",
        "10.12677/met.2021.101007": "徐德山", "10.12677/ojtt.2025.144040": "杨子赢",
        "10.12677/sa.2022.111018": "曹文彦",
    }
    assert {c["source_publication_doi"] for c in core} == set(core_sources)
    for c in core:
        doi = c["source_publication_doi"]
        assert c["source_region"] == "CN" and c["source_license"] == "CC-BY-4.0"
        assert c["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
        assert core_sources[doi] in c["attribution_and_changes"] and doi in c["source_locator"]
        assert all(other == doi or other not in c["attribution_and_changes"] for other in core_sources)
        assert "Hans Publishers Inc." in c["attribution_and_changes"] and "第三方素材" in c["attribution_and_changes"]
        assert "source_doi" not in c and "en_source_expansion" not in c and "en_source_abbreviation" not in c
        assert c["en_verification_status"] == ("UNVERIFIED_RESEARCH_ENGLISH" if c["card_id"] in missing else "SOURCE_RESEARCH_WORD_FORM")
    assert by_id["CN-CORE-12"]["en_original"] == "Axle"
    assert by_id["CN-CORE-13"]["en_original"] == "Diesel Locomotive"
    assert "柴油动力研究语境" in by_id["CN-CORE-13"]["distinction"]
    info = cards[214:224]
    assert len(info) == 10 and all(c["source_region"] == "CN" for c in info)
    assert {c["card_id"] for c in info if c["en_original"]} == {"CN-INFO-01", "CN-INFO-02", "CN-INFO-04"}
    info_dois = {"10.12677/hjwc.2020.105009", "10.12677/sd.2019.93042"}
    assert {c["source_publication_doi"] for c in info[:4]} == info_dois
    for c in info[:4]:
        assert c["source_license"] == "CC-BY-4.0" and c["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
        assert c["en_verification_status"] == ("SOURCE_RESEARCH_WORD_FORM" if c["en_original"] else "UNVERIFIED_RESEARCH_ENGLISH")
        assert "source_doi" not in c and "zh_source_original" not in c
        assert c["source_publication_doi"] in c["source_locator"] and "Hans Publishers Inc." in c["attribution_and_changes"]
        assert ("兰蓉" if c["card_id"] == "CN-INFO-04" else "林峰") in c["attribution_and_changes"]
    assert {c["card_id"] for c in info if "中文教学限定" in c["zh_display"]} == {"CN-INFO-02","CN-INFO-04"}
    assert {c["card_id"] for c in info if "source_context_links" in c} == {
        "CN-INFO-03","CN-INFO-04","CN-INFO-05","CN-INFO-06","CN-INFO-10"}
    official_versions = ("2018年第8号","2018年第8号","2022年第39号","2023年第5号","2022年第37号","2018年第8号")
    for c, version in zip(info[4:], official_versions):
        assert c["source_license"] == "PRC Copyright Law Article 5(1) official legal-document exclusion"
        assert c["license_url"] == "https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
        assert c["en_verification_status"] == "UNVERIFIED_OFFICIAL_ENGLISH" and not c["en_original"]
        assert version in c["source_locator"] and version in c["attribution_and_changes"]
        assert c["concept_evidence"] == "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        if "source_context_links" in c:
            assert "2026年第18号" in c["attribution_and_changes"] and "不判断现行效力" in c["source_context_notice"]
    new = cards[224:243]
    assert len(new) == 19 and all(c["source_region"] == "CN" for c in new)
    assert sum(bool(c["en_original"]) for c in new) == 8
    assert len({c["source_publication_doi"] for c in new[:9]}) == 8
    assert {c["card_id"] for c in new if not c["en_original"]} == {"CN-VEH-03", "CN-VEH-06", "CN-VEH-07", "CN-VEH-08", "CN-VEH-09", *{f"CN-STAT-{i:02}" for i in range(3,9)}}
    for c in new[:9]:
        assert c["source_license"] == "CC-BY-4.0" and c["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
        assert c["source_publication_doi"] in c["source_locator"] and "Hans Publishers Inc." in c["attribution_and_changes"]
        assert c["en_verification_status"] == ("SOURCE_RESEARCH_WORD_FORM" if c["en_original"] else "UNVERIFIED_RESEARCH_ENGLISH")
        assert "source_doi" not in c and "zh_source_original" not in c
    for c in new[9:]:
        assert c["source_license"] == "PRC Copyright Law Article 5(1) official legal-document exclusion"
        assert c["license_url"] == "https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
        assert c["en_verification_status"] == "UNVERIFIED_OFFICIAL_ENGLISH"
        assert c["concept_evidence"] == "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE"
        assert "独立原创教育释义" in c["attribution_and_changes"]
    assert by_id["CN-VEH-04"]["en_original"] == "trailers"
    assert by_id["CN-VEH-02"]["en_original"] == "Multiple Unit Trains"
    assert by_id["CN-STAT-05"]["en_original"] == ""
    infra = cards[243:267]
    assert len(infra) == 24
    assert len({c["source_publication_doi"] for c in infra[:13]}) == 13
    assert {c["en_verification_status"] for c in infra[:13]} == {"SOURCE_RESEARCH_WORD_FORM"}
    assert {c["en_verification_status"] for c in infra[13:]} == {"UNVERIFIED_OFFICIAL_ENGLISH"}
    assert sum(bool(c["en_original"]) for c in infra) == 13
    for c in infra[:13]:
        assert c["source_region"] == "CN" and c["source_license"] == "CC-BY-4.0"
        assert c["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
        assert c["source_publication_doi"] in c["source_locator"] and "Hans Publishers Inc." in c["attribution_and_changes"]
        assert "source_doi" not in c and "zh_source_original" not in c
    for c in infra[13:]:
        assert c["source_region"] == "CN" and c["source_license"] == "PRC Copyright Law Article 5(1) official legal-document exclusion"
        assert c["license_url"] == "https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
        assert c["concept_evidence"] == "OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE" and c["en_original"] == ""
    assert by_id["CN-INFRA-07"]["en_original"] == "Arrival-Departure Track"
    assert by_id["CN-INFRA-08"]["en_original"] == "Rail Fastener System"
    assert by_id["CN-BT-11"]["en_original"] == "arch crown"
    assert "2024年" in by_id["CN-LOG-05"]["source_context_notice"]
    count = 0
    params = StdioServerParameters(command=sys.executable, args=["-B", str(SCRIPT), "--stdio"])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        init = await client.initialize()
        tools = (await client.list_tools()).tools
        assert [t.name for t in tools] == ["lookup_education_card"]
        ann = tools[0].annotations
        assert ann.readOnlyHint and ann.destructiveHint is False and ann.openWorldHint is False
        assert not (await client.list_resources()).resources
        assert not (await client.list_resource_templates()).resourceTemplates
        assert not (await client.list_prompts()).prompts
        for card in cards:
            for field in ("card_id", "zh_display", "en_original") if card["en_original"] else ("card_id", "zh_display"):
                query = "  " + card[field].upper() + "  "
                r = await client.call_tool("lookup_education_card", {"query": query})
                assert not r.isError
                expected = lookup_cards(cards, query)
                assert r.structuredContent == expected
                assert r.structuredContent["status"] == "EDUCATION_CARD"
                assert r.structuredContent["items"] == [card]
                count += 1
        marked = [c for c in cards if c["zh_display"].endswith(
            ("（中文编辑拟称）", "（跨来源中文教学名）", "（中文教学限定）"))]
        assert len(marked) == 94
        for card in marked:
            bare = card["zh_display"].rsplit("（", 1)[0]
            r = await client.call_tool("lookup_education_card", {"query": bare})
            assert r.structuredContent["status"] == "EDUCATION_CARD"
            assert r.structuredContent["items"] == [card]
        for original, expansion in expansions.items():
            r = await client.call_tool("lookup_education_card", {"query": " " + expansion.upper() + " "})
            assert not r.isError and r.structuredContent["items"] == [next(c for c in gb if c["en_original"] == original)]
            assert r.structuredContent["status"] == "EDUCATION_CARD"
        for doi, names in research_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": " " + doi.upper() + " "})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(names)>1 else "EDUCATION_CARD")
            assert [item["zh_display"] for item in r.structuredContent["items"]] == names
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#keyword-{i}" for i in range(1,len(names)+1)]
        for doi, slugs in new_research_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == "AMBIGUOUS"
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for doi, slugs in fourth_research_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(slugs)>1 else "EDUCATION_CARD")
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for doi, (slugs, _) in sixth_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(slugs)>1 else "EDUCATION_CARD")
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for cid, original in limited.items():
            r = await client.call_tool("lookup_education_card", {"query": original})
            assert r.structuredContent["status"] == "EDUCATION_CARD" and r.structuredContent["items"] == [by_id[cid]]
        for doi, (slugs, _) in seventh_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(slugs)>1 else "EDUCATION_CARD")
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for cid, original in seventh_limited.items():
            r = await client.call_tool("lookup_education_card", {"query": original})
            assert r.structuredContent["status"] == "EDUCATION_CARD" and r.structuredContent["items"] == [by_id[cid]]
        for abbr, (full, cid) in acronyms.items():
            for query in (abbr, full):
                r = await client.call_tool("lookup_education_card", {"query": " " + query.lower() + " "})
                assert r.structuredContent["status"] == "EDUCATION_CARD" and r.structuredContent["items"] == [by_id[cid]]
        for doi, (slugs, _) in tenth_sources.items():
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent["status"] == ("AMBIGUOUS" if len(slugs)>1 else "EDUCATION_CARD")
            assert [item["card_id"] for item in r.structuredContent["items"]] == [
                f"{doi}#term-{slug}" for slug in slugs]
        for cid, original in tenth_limited.items():
            r = await client.call_tool("lookup_education_card", {"query": original})
            assert r.structuredContent["status"] == "EDUCATION_CARD" and r.structuredContent["items"] == [by_id[cid]]
        for query in ("", "   ", "train", "pkm", "请介绍旅客列车", "../KNOWLEDGE-CARDS.md", "Q0", "https://example.org", "Q11837086", "candidate_id", "10.12677/sd.2020.101002#keyword-9", "Q10697785", "Q114646783", "Q7284235", "10.3390/math12243947#keyword-1", "ticket hall", "Q5695945", "Satisfaction", "Promoting Railway Instead of Road Transport", "10.12677/ojtt.2021.105035#term-promoting-railway-instead-of-road-transport", "Failed to call", "Operating expenditure", "Capital", "ORR", "GB-ORR-unknown", "https://www.orr.gov.uk/glossary", "英国铁路资本性支出", "请解释 CAPEX", "Passenger Flow Lines", "公交化", "银发旅游列车购票资格", "Guidance", "Travel Service", "10.12677/ojtt.2024.131004#keyword-2", "适老化", "CTC", "AT", "AFC system", "Train Control", "铁路专用通信", "无线通信", "Interlocking Tables", "请解释轨道电路", "EU-2021-782", "EU-2018-643", "32021R0782", "32018R0643", eu_policy, "https://eur-lex.europa.eu/eli/reg/2021/782/oj?locale=en", "person with disabilities", "PRM", "train km", "through-ticket", "EU-2012-34", "EU-2007-1370", "32012L0034", "32007R1370", "https://eur-lex.europa.eu/eli/dir/2012/34/oj/eng", "https://eur-lex.europa.eu/eli/reg/2007/1370/oj", "direct award", "value", "general rule", "licence fee", "Empty Container Dispatching", "Dispatching", "dry port", "container train", "rail-truck intermodal terminal", "10.12677/mse.2026.152042#term-empty-container-dispatching", "最后一公里", "Urban Rail Transit", "请解释运输组织", "—", "unknown", "UNVERIFIED_OFFICIAL_ENGLISH", "https://ipc.court.gov.cn/zh-cn/news/view-6244.html", "https://source.nra.gov.cn/xxgk/gkml/ztjg/gfzd/bmgz/202602/t20260226_350797.shtml", "https://xxgk.mot.gov.cn/2020/jigou/fgs/202211/t20221117_3710710.html", "https://source.nra.gov.cn/xxgk/gkml/ztjg/gfzd/fl/202111/t20211111_261214.shtml", "CN-F-02", "铁路法", "UNVERIFIED_RESEARCH_ENGLISH", "SOURCE_RESEARCH_WORD_FORM", "CN-CORE-15", "sleeper", "通信系统", "传输系统", "广播系统", "CN-INFO-11", "https://xxgk.mot.gov.cn/gz/202112/t20211224_3632837.html", "https://xxgk.mot.gov.cn/2020/jigou/fgs/202611/t20261116_4227791.html"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent == {"status": "NOT_FOUND", "notice": NOTICE, "items": []}
        r = await client.call_tool("write_file", {"path": "some.txt"})
        assert r.isError
        # Axle was intentionally an old absence; it is now source-backed.
        for query in ("axle", "车轴"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent["items"] == [by_id["CN-CORE-12"]]
        for doi in core_sources:
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent == lookup_cards(cards[:200], doi)
        for q in ("双块式无砟轨道", "无砟轨道"):
            r = await client.call_tool("lookup_education_card", {"query": q})
            assert r.structuredContent["status"] == "EDUCATION_CARD"
            assert r.structuredContent["items"] == ([by_id["CN-CORE-04"]] if q == "无砟轨道" else [by_id["10.12677/ojtt.2022.116046#term-double-block-ballastless-track"]])
        for doi in info_dois:
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent == lookup_cards(cards[:214], doi)
        for q in ("无线通信系统", "地铁服务质量"):
            r = await client.call_tool("lookup_education_card", {"query": q})
            assert r.structuredContent == lookup_cards(cards[:214], q)
        for query in ("动车", "拖车", "EMU", "motor car", "trailer", "UNVERIFIED_RESEARCH_ENGLISH", "UNVERIFIED_OFFICIAL_ENGLISH", "10.12677/ojtt.2023.123023"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent == lookup_cards(cards[:224], query)
            assert r.structuredContent["status"] == "NOT_FOUND"
        for doi in {c["source_publication_doi"] for c in new[:9]}:
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent == lookup_cards(cards[:224], doi)
        for query in ("Fastener System", "Arrival-Departure Tracks", "main beam", "vault", "bridge piers", "CN-INFRA-09", "CN-BT-12", "CN-LOG-06", "https://xzfg.moj.gov.cn/front/law/detail?LawID=364"):
            r = await client.call_tool("lookup_education_card", {"query": query})
            assert r.structuredContent == lookup_cards(cards[:243], query)
            assert r.structuredContent["status"] == "NOT_FOUND"
        for doi in {c["source_publication_doi"] for c in infra[:13]}:
            r = await client.call_tool("lookup_education_card", {"query": doi})
            assert r.structuredContent == lookup_cards(cards[:243], doi)
    assert count == 1231
    print(f"Real SDK {init.protocolVersion}: 497 cards, {count} exact calls, 94 marked bare names (34 EU), 4 old expansions, 4 explicit acronym/full forms, 8 original Chinese forms, 48 DOI calls (18 conflicts), legacy misses")
    # Independent same-label fixture tests conflict behavior, not the shipped card table.
    fixture = copy.deepcopy(cards[:2])
    fixture[1]["zh_display"] = fixture[0]["zh_display"]
    r = lookup_cards(fixture, fixture[0]["zh_display"])
    assert r["status"] == "AMBIGUOUS" and len(r["items"]) == 2
    assert lookup_cards(fixture, fixture[1]["card_id"])["items"] == [fixture[1]]
    # Match an explicit source expansion colliding with another full label.
    fixture = copy.deepcopy(gb[:2])
    fixture[1]["en_original"] = fixture[0]["en_source_expansion"]
    assert lookup_cards(fixture, fixture[0]["en_source_expansion"])["status"] == "AMBIGUOUS"
    # Exercise the exact CLI entry point without needing MCP imports at startup.
    run = subprocess.run([sys.executable, "-B", str(SCRIPT), "--lookup", "吨公里"],
                         capture_output=True, text=True, check=True, timeout=10)
    assert json.loads(run.stdout)["items"][0]["source_license"] == "CC-BY-3.0-IGO"
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        shutil.copyfile(SCRIPT, p / SCRIPT.name)
        # Without an explicit mode, no data file is read even if absent.
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name)],
                             capture_output=True, text=True, timeout=10)
        assert run.returncode == 2 and "FileNotFoundError" not in run.stderr
        filenames = ("KNOWLEDGE-CARDS.md", "KNOWLEDGE-CARDS-2.md", "KNOWLEDGE-CARDS-3.md", "KNOWLEDGE-CARDS-4.md", "KNOWLEDGE-CARDS-5-GB.md", "KNOWLEDGE-CARDS-6.md", "KNOWLEDGE-CARDS-7.md", "KNOWLEDGE-CARDS-8-EU.md", "KNOWLEDGE-CARDS-9-EU.md", "KNOWLEDGE-CARDS-10.md", "KNOWLEDGE-CARDS-11-CN.md", "KNOWLEDGE-CARDS-12-CN-CORE.md", "KNOWLEDGE-CARDS-13-CN-INFO.md", "KNOWLEDGE-CARDS-14-CN-VEH-STAT.md", "KNOWLEDGE-CARDS-15-CN-INFRA-BT-LOG.md", "KNOWLEDGE-CARDS-16-EXTENDED.json")
        shutil.copyfile(SCRIPT.with_name(filenames[0]), p / filenames[0])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and not run.stdout
        # Test third-file absence as well as the earlier missing-second test.
        shutil.copyfile(SCRIPT.with_name(filenames[1]), p / filenames[1])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[2] in run.stderr and not run.stdout
        # The fourth required source must not be silently skipped either.
        shutil.copyfile(SCRIPT.with_name(filenames[2]), p / filenames[2])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[3] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[3]), p / filenames[3])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[4] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[4]), p / filenames[4])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[5] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[5]), p / filenames[5])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[6] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[6]), p / filenames[6])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[7] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[7]), p / filenames[7])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[8] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[8]), p / filenames[8])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[9] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[9]), p / filenames[9])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[10] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[10]), p / filenames[10])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[11] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[11]), p / filenames[11])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[12] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[12]), p / filenames[12])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[13] in run.stderr and not run.stdout
        shutil.copyfile(SCRIPT.with_name(filenames[13]), p / filenames[13])
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[14] in run.stderr and not run.stdout
        # Also test absence of the very first pinned source.
        (p / filenames[0]).unlink()
        run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                             capture_output=True, text=True, timeout=20)
        assert run.returncode != 0 and filenames[0] in run.stderr and not run.stdout
        for name in filenames:
            for original in filenames:
                shutil.copyfile(SCRIPT.with_name(original), p / original)
            with (p / name).open("a", encoding="utf-8") as f:
                f.write("\nmodified\n")
            run = subprocess.run([sys.executable, "-B", str(p / SCRIPT.name), "--lookup", "人公里"],
                                 capture_output=True, text=True, timeout=20)
            assert run.returncode != 0 and "校验失败" in run.stderr and name in run.stderr and not run.stdout
    print("Conflict, CLI provenance, missing explicit mode, tamper rejection OK")


if __name__ == "__main__":
    asyncio.run(check())
