"""Independent checks of 0.1.4 new word-form facts and license boundaries."""
import collections
import json
from pathlib import Path
import runpy
import unicodedata
import unittest
import railterms_education

P=Path(railterms_education.__file__).resolve().parent/"payload"
cards=runpy.run_path(str(P/"card_demo.py"))["load_cards"]()
new=cards[267:325]
CC="https://creativecommons.org/licenses/by/4.0/"
LEGAL="https://ipc.court.gov.cn/zh-cn/news/view-6244.html"
LEGAL_LABEL="PRC Copyright Law Article 5(1) official legal-document exclusion"

def norm(value):
    return " ".join(unicodedata.normalize("NFKC",value).strip().casefold().split())

def forms(c):
    name=c["zh_display"]
    for suffix in ("（中文编辑拟称）","（跨来源中文教学名）","（中文教学限定）"):
        name=name.removesuffix(suffix)
    return {norm(z) for z in (c["zh_display"],name,c["en_original"],c.get("zh_source_original",""),
                              c.get("en_source_expansion",""),c.get("en_source_abbreviation","")) if z}

class ExtendedTests(unittest.TestCase):
    def test_count_and_unique_word_forms(self):
        self.assertEqual(len(cards),363)
        self.assertEqual(len(new),58)
        old={f for c in cards[:267] for f in forms(c)}
        seen=set(old)
        for c in new:
            f=forms(c)
            self.assertFalse(f&seen,c["card_id"])
            seen.update(f)
        self.assertEqual(collections.Counter(c["card_id"].split("-")[1] for c in new),{"PAX":23,"VEH":25,"BT2":10})
    def test_exact_english_states(self):
        self.assertEqual(collections.Counter(c["en_verification_status"] for c in new),
           {"UNVERIFIED_OFFICIAL_ENGLISH":26,"UNVERIFIED_RESEARCH_ENGLISH":18,"SOURCE_RESEARCH_WORD_FORM":14})
        self.assertEqual({c["en_original"] for c in new if c["en_original"]},
          {"Ticket Barrier","Luggage Deposit","dynamic pricing method","luggage rack","Maglev Train",
           "Metro Vehicle","Tram","seats","Ride Comfort","Passenger Pressure Comfort","Thermal Comfort",
           "air quality inside the train","Karst Tunnel","Single-Line Tunnel"})
        for c in new:
            if c["en_verification_status"]!="SOURCE_RESEARCH_WORD_FORM":self.assertEqual(c["en_original"],"")
    def test_license_and_provenance(self):
        self.assertEqual(collections.Counter(c["source_license"] for c in new),{"CC-BY-4.0":32,LEGAL_LABEL:26})
        for c in new:
            self.assertTrue(c["source_locator"] and c["attribution_and_changes"] and c["scope"] and c["source_links"])
            self.assertTrue(all(x["url"].startswith("https://") for x in c["source_links"]))
            if c["source_license"]==LEGAL_LABEL:
                self.assertEqual(c["license_url"],LEGAL)
                self.assertNotIn("source_publication_doi",c)
                self.assertEqual(c["concept_evidence"],"OFFICIAL_WORD_FORM_EDUCATIONAL_PARAPHRASE")
            else:
                self.assertEqual(c["license_url"],CC)
                self.assertTrue(c["source_publication_doi"])
                self.assertIn("https://doi.org/"+c["source_publication_doi"],[x["url"] for x in c["source_links"]])
            self.assertNotIn("source_doi",c)
            self.assertNotIn("Muse",json.dumps(c,ensure_ascii=False))
    def test_reviewed_meanings(self):
        d={c["card_id"]:c["explanation"] for c in new}
        self.assertEqual(d['CN-BT2-01'],'道路从铁路上方跨越的立体交叉桥梁类别。')
        self.assertEqual(d['CN-BT2-07'],'地表附近形成覆盖式洞体的一类隧道相关构筑物。')
        self.assertEqual(d['CN-PAX-20'],'旅客主动补缴应付票款的票务行为类别。')
        self.assertEqual(d['CN-PAX-08'],'不同运输方式之间用于联运旅客换乘衔接的通道类设施。')

    def test_same_source_boundary(self):
        d={c["card_id"]:c for c in new}
        self.assertEqual(d["CN-VEH-23"]["en_original"],"luggage rack")
        self.assertNotIn("zh_source_word_forms",d["CN-VEH-23"])
        self.assertIn("中文编辑拟称",d["CN-VEH-23"]["zh_name_basis"])
        self.assertEqual(d["CN-VEH-23"]["source_region"],"INTL")
        self.assertTrue(d["CN-VEH-23"]["source_context_links"])
        self.assertEqual(d["CN-VEH-29"]["en_original"],"")
        self.assertEqual(d["CN-BT2-10"]["en_original"],"")
        self.assertNotIn("CN-PAX-23",d)
        self.assertNotIn("CN-PAX-24",d)

if __name__=="__main__":unittest.main()
