"""0.1.8 reviewed fact additions, metadata classification and future-date boundary."""
from pathlib import Path
import sys
import unittest
from collections import Counter
PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo as cd
import candidate_navigation as nav
from railterms_education import standards as st

STAT_CODE="国铁综〔2024〕16号"
STAT_IDS=["CN-STAT-02","CN-STAT-03","CN-STAT-04","CN-STAT-07","CN-STAT-08"]
NEW_LINKS=[("CN-INFO-03","交通运输部令2018年第8号"),("CN-INFO-03","交通运输部令2026年第18号"),("CN-PAX-02","交通运输部令2022年第37号"),("10.12677/design.2023.82058#term-guidance-system","交通运输部令2022年第37号"),("CN-SVC3-04","交运规〔2025〕3号"),("CN-GPUB-02","中华人民共和国主席令第6号（2023）"),("CN-STAT-06",STAT_CODE),("CN-STAT-05",STAT_CODE),("CN-CORE-14",STAT_CODE),("10.3390/su18126037#term-average-transport-distance",STAT_CODE)]
BILINGUAL="regional (suburban) railway"
NEWS_CODE="国家铁路局2026-12-17统计发布稿"

class Round018Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=cd.load_cards()
        cls.nav=nav.Navigator(cls.cards)
        cls.index=st._load_index()
    def test_16_new_word_forms(self):
        new=self.cards[395:411]
        self.assertEqual(len(new),16)
        self.assertEqual(Counter(x["card_id"].split("-")[1] for x in new),{"STAT4":5,"GPUB":4,"TOUR":3,"QUAL":2,"GLOG":1,"GOVSVC":1})
        seen={nav.norm(v) for c in self.cards[:395] for _,v in nav.forms(c)}
        for c in new:
            f={nav.norm(v) for _,v in nav.forms(c)}
            self.assertFalse(f&seen,c["card_id"]);seen.update(f)
            self.assertEqual(c["source_license"],cd.CN_LEGAL_LABEL);self.assertEqual(c["en_original"],"")
            self.assertEqual(cd.lookup_cards(self.cards,c["zh_display"])["items"],[c])
            self.assertEqual([x["card_id"] for x in self.nav.search("铁路术语："+c["zh_display"],True)["items"]],[c["card_id"]])
    def test_high_speed_express_statistical_weight(self):
        expected={
            "CN-STAT4-03":"反映一定时期内高铁快运所发送物品重量的统计指标。",
            "CN-STAT4-04":"反映高铁快运所承运物品重量及相应运输距离的运输工作量指标。",
        }
        for cid,explanation in expected.items():
            card=cd.lookup_cards(self.cards,cid)["items"][0]
            self.assertEqual(card["explanation"],explanation)
            self.assertNotIn("数量",card["explanation"])
            self.assertIn("重量",card["explanation"])
    def test_statistical_provenance_notice_dates(self):
        for i in range(1,6):
            card=cd.lookup_cards(self.cards,f"CN-STAT4-0{i}")["items"][0]
            note=card["attribution_and_changes"]
            self.assertIn("2024-08-28公开",note);self.assertIn("成文2024-08-20",note);self.assertNotIn("2024-08-29",note)
        ids=STAT_IDS+["CN-STAT-06","CN-STAT-05","CN-CORE-14","10.3390/su18126037#term-average-transport-distance"]
        for cid in ids:
            row=next(x for x in self.index.records[cid] if x["reference_code"]==STAT_CODE)
            note=row["notes"]
            self.assertIn("2024-08-28公开",note);self.assertIn("2024-08-20签发",note);self.assertNotIn("2024-08-29",note)
            self.assertIn("有效期至2027年7月",note);self.assertIn("国统制〔2024〕131号",note)
    def test_new_links_and_old_metadata(self):
        for cid,code in NEW_LINKS:
            self.assertEqual(sum(x["reference_code"]==code for x in self.index.records[cid]),1,(cid,code))
        for cid in STAT_IDS:
            r=next(x for x in self.index.records[cid] if x["reference_code"]==STAT_CODE)
            self.assertIn("国统制〔2024〕131号",r["notes"])
            self.assertTrue(any("www.stats.gov.cn/" in x for x in r["source_urls"]))
            self.assertTrue(any(".pdf#page=" in x for x in r["source_urls"]))
            self.assertIsNone(r["effective"])
        for cid in ("CN-CORE-14","10.3390/su18126037#term-average-transport-distance"):
            r=next(x for x in self.index.records[cid] if x["reference_code"]==STAT_CODE)
            self.assertEqual(r["relation"],"TOPIC_RELATED");self.assertIsNone(r["locator"]);self.assertIn("实际源词与出处",r["notes"]);self.assertIn("同义",r["notes"])
        self.assertTrue(any(x["reference_code"]==STAT_CODE and x["relation"]=="EXACT_WORD_FORM" and "第14项" in x["locator"] for x in self.index.records["CN-STAT2-03"]))
        row=next(x for x in self.index.records["CN-CORE-14"] if x["reference_code"]==NEWS_CODE)
        self.assertEqual((row["kind"],row["relation"],row["status_at_check"],row["rights_basis"],row["locator"]),("statistical","EXACT_WORD_FORM","UNKNOWN","PUBLIC_METADATA_REFERENCE_ONLY","标题"))
        self.assertIn("不主张新闻正文再分发授权",row["notes"])
    def test_snapshot_future_boundary(self):
        for date,expect in [("2026-12-28",("CURRENT","NOT_YET_EFFECTIVE")),("2027-02-28",("UNKNOWN","UNKNOWN")),("2027-03-01",("UNKNOWN","UNKNOWN"))]:
            r={x["reference_code"]:x for x in self.index.lookup("CN-INFO-03",date)["items"]}
            a=r["交通运输部令2018年第8号"];b=r["交通运输部令2026年第18号"]
            self.assertEqual((a["status_as_of"],b["status_as_of"]),expect)
            self.assertIsNone(a["repealed"])
            if date>"2026-12-28":self.assertTrue(a["stale"] and b["stale"])
    def test_new_independent_research_english(self):
        r=cd.lookup_cards(self.cards,BILINGUAL)
        self.assertEqual(r["status"],"EDUCATION_CARD");c=r["items"][0]
        self.assertEqual(c["card_id"],"CN-LINE2-03");self.assertEqual(c["en_original"],"")
        e=c["independent_research_english"]
        self.assertEqual(e["source"]["doi"],"10.12677/mos.2025.147529");self.assertEqual(c["source_license"],cd.CN_LEGAL_LABEL);self.assertTrue(e["recommended_index"])
        n=self.nav.search("railway terminology: "+BILINGUAL)
        self.assertEqual(n["items"][0]["card_id"],"CN-LINE2-03")
        self.assertEqual(n["items"][0]["independent_research_english"],e)
        self.assertEqual(cd.lookup_cards(self.cards,"regional suburban railway")["status"],"NOT_FOUND")
        self.assertEqual(self.index.lookup(BILINGUAL)["status"],"NOT_FOUND")
        self.assertEqual(sum("independent_research_english" in c for c in self.cards),10)
        self.assertEqual(sum(c.get("independent_research_english",{}).get("recommended_index",False) for c in self.cards),8)
if __name__=="__main__":unittest.main()
