"""0.1.7 incremental data and review-specific regression."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo as cd
import candidate_navigation as nav
from railterms_education import standards as st

FREIGHT_IDS=["CN-F-01",*(f"CN-F-{i:02}" for i in range(3,14))]
FREIGHT_STATUS=[
 ("2026-02-02","UNKNOWN","HISTORICAL_INTERVAL_NOT_VERIFIED",False),
 ("2026-02-03","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-02-25","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-04-30","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-05-01","UNKNOWN","HISTORICAL_INTERVAL_NOT_VERIFIED",False),
 ("2026-12-28","CURRENT","CHECK_DATE_SNAPSHOT",False)]
OLD_RULE_STATUS=[
 ("2026-12-28","CURRENT","CHECK_DATE_SNAPSHOT",False),
 ("2027-02-28","UNKNOWN","AFTER_CHECK_DATE",True),
 ("2027-03-01","UNKNOWN","AFTER_CHECK_DATE",True)]
OLD_IDS=["CN-INFO-05", "CN-INFO-06", "CN-INFO-10"]

class Round017Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=cd.load_cards()
        cls.nav=nav.Navigator(cls.cards)
        cls.index=st._load_index()
    def test_new_cards(self):
        c=self.cards[378:395]
        self.assertEqual(len(c),17)
        self.assertEqual(Counter(x["source_license"] for x in c),{cd.CN_LEGAL_LABEL:14,"CC-BY-4.0":3})
        self.assertEqual(Counter(x["card_id"].split("-")[1] for x in c),{"SVC3":5,"STAT3":5,"GREEN3":2,"GPUB":2,"ECON":3})
        seen={nav.norm(v) for x in self.cards[:378] for _,v in nav.forms(x)}
        for x in c:
            f={nav.norm(v) for _,v in nav.forms(x)}
            self.assertFalse(f&seen,x["card_id"])
            seen.update(f)
            self.assertTrue(x["source_links"] and x["attribution_and_changes"] and x["source_locator"])
            self.assertEqual(cd.lookup_cards(self.cards,x["zh_display"])["items"],[x])
            self.assertEqual([i["card_id"] for i in self.nav.search("铁路术语："+x["zh_display"],True)["items"]],[x["card_id"]])
        self.assertEqual([x["en_original"] for x in c if x["en_original"]],["Economic Connection Strength"])
        self.assertEqual(cd.lookup_cards(self.cards,"铁路装车数")["status"],"NOT_FOUND")

    def test_association_corrections_exact(self):
        for cid in FREIGHT_IDS:
            rows=[r for r in self.index.records[cid] if r["reference_code"]=="交通运输部令2026年第2号"]
            self.assertEqual(len(rows),1,cid);r=rows[0]
            self.assertEqual(r["published"],"2026-02-03")
            self.assertIn("网页公开日2026-02-26",r["notes"])
            self.assertTrue(any(x.endswith("W020260226551364108827.pdf#page=1") for x in r["source_urls"]))
        for cid in ("CN-VEH-07","CN-VEH-08","CN-VEH-09"):
            r=next(r for r in self.index.records[cid] if r["reference_code"]=="交通运输部令2024年第9号")
            self.assertEqual(r["replaces"],["交通运输部令2019年第43号"])
            self.assertIn("不推定旧版相应术语或正文一一对应",r["notes"])
        for cid in OLD_IDS:
            r=next(r for r in self.index.records[cid] if r["reference_code"]=="交通运输部令2018年第8号")
            self.assertEqual(r["status_at_check"],"CURRENT");self.assertIsNone(r["repealed"])

    def test_historical_matrix(self):
        count=0
        for ids,code,cases in [(FREIGHT_IDS,"交通运输部令2026年第2号",FREIGHT_STATUS),(OLD_IDS,"交通运输部令2018年第8号",OLD_RULE_STATUS)]:
            for cid in ids:
                for day,status,basis,stale in cases:
                    r=next(r for r in self.index.lookup(cid,day)["items"] if r["reference_code"]==code)
                    self.assertEqual((r["status_as_of"],r["status_basis"],r["stale"]),(status,basis,stale),(cid,day))
                    count+=1
        self.assertEqual(count,81)

    def test_research_english_evidence(self):
        r=cd.lookup_cards(self.cards,"ballast-bed")
        self.assertEqual(r["status"],"EDUCATION_CARD");c=r["items"][0]
        self.assertEqual(c["card_id"],"CN-CORE-06");self.assertEqual(c["en_original"],"")
        e=c["independent_research_english"];self.assertEqual(e["source"]["doi"],"10.12677/ojtt.2023.126058")
        self.assertEqual(e["source"]["source_license"],"CC-BY-4.0");self.assertTrue(e["recommended_index"])
        n=self.nav.search("railway terminology: ballast-bed")
        self.assertEqual(n["items"][0]["card_id"],"CN-CORE-06");self.assertEqual(n["items"][0]["independent_research_english"],e)
        self.assertEqual(cd.lookup_cards(self.cards,"ballast bed")["status"],"NOT_FOUND")
        self.assertEqual(self.index.lookup("ballast-bed")["status"],"NOT_FOUND")
        self.assertEqual(sum("independent_research_english" in c for c in self.cards),10)
        self.assertEqual(sum(c.get("independent_research_english",{}).get("recommended_index",False) for c in self.cards),8)

if __name__=="__main__":unittest.main()
