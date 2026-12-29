"""Release 0.1.6 official-document word-form additions: source, scope and alias boundaries."""
import json
from pathlib import Path
import runpy
import sys
import unittest
from collections import Counter
from urllib.parse import urlsplit

PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo
import candidate_navigation as nav

class NewOfficialCardsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=card_demo.load_cards()
        cls.new=cls.cards[363:378]
        cls.by_id={c["card_id"]:c for c in cls.new}
        cls.navigator=nav.Navigator(cls.cards)

    def test_count_and_distinct_word_forms(self):
        self.assertEqual(len(self.cards),497)
        self.assertEqual(len(self.by_id),15)
        self.assertEqual(Counter(c["card_id"].split("-")[1] for c in self.new),{"PUB":6,"STAT2":4,"GREEN2":2,"LINE2":3})
        seen={nav.norm(v) for c in self.cards[:363] for _,v in nav.forms(c)}
        for c in self.new:
            forms={nav.norm(v) for _,v in nav.forms(c)}
            self.assertFalse(seen&forms,c["card_id"])
            seen.update(forms)

    def test_provenance_english_and_rights(self):
        for c in self.new:
            self.assertEqual(c["source_license"],card_demo.CN_LEGAL_LABEL)
            self.assertEqual(c["license_url"],card_demo.CN_LEGAL_URL)
            self.assertEqual(c["en_original"],"")
            self.assertEqual(c["en_verification_status"],"UNVERIFIED_OFFICIAL_ENGLISH")
            self.assertEqual(c["concept_evidence"],"OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE")
            if c["card_id"]=="CN-LINE2-03":
                # 0.1.8 appends one separately attributed research word form;
                # the original formal-document card remains unchanged.
                e=c["independent_research_english"]
                self.assertEqual(e["baseline_en_original"],"")
                self.assertEqual(e["baseline_source_license"],card_demo.CN_LEGAL_LABEL)
                self.assertEqual(e["source"]["source_license"],"CC-BY-4.0")
            else:
                self.assertNotIn("independent_research_english",c)
            self.assertNotIn("source_doi",c)
            self.assertTrue(c["source_locator"] and c["attribution_and_changes"])
            for x in c["source_links"]+c.get("source_context_links",[]):
                u=urlsplit(x["url"])
                self.assertEqual(u.scheme,"https")
                self.assertTrue(u.hostname.endswith(".gov.cn"))

    def test_precise_word_forms_only(self):
        for c in self.new:
            for q in (c["card_id"],c["zh_display"]):
                r=card_demo.lookup_cards(self.cards,q)
                self.assertEqual(r["items"],[c])
            r=self.navigator.search("铁路术语："+c["zh_display"],True)
            self.assertEqual([x["card_id"] for x in r["items"]],[c["card_id"]])
        for q in ("行包发送量","铁路路网密度","特别用途线","电子发票","station track","depot track"):
            self.assertEqual(card_demo.lookup_cards(self.cards,q)["status"],"NOT_FOUND",q)

    def test_round010_turnover_word_form(self):
        r=card_demo.lookup_cards(self.cards,"换算周转量")
        self.assertEqual([c["card_id"] for c in r["items"]],["CN-STAT5-02"])

    def test_semantic_distinctions(self):
        self.assertIn("不判断当前版本状态",self.by_id["CN-LINE2-01"]["attribution_and_changes"])
        self.assertIn("不作同义",self.by_id["CN-LINE2-03"]["distinction"])
        self.assertIn("财务发票语境不同",self.by_id["CN-PUB-05"]["distinction"])
        self.assertIn("不直接代表某种正式认证", self.by_id["CN-GREEN2-01"]["distinction"])
        self.assertIn("不确认为当前统计口径",self.by_id["CN-STAT2-01"]["attribution_and_changes"])
        self.assertEqual(sum("independent_research_english" in c for c in self.cards),10)

if __name__=="__main__":unittest.main()
