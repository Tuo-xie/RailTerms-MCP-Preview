"""Reviewed narrow distinctions without aliasing or source changes."""
from pathlib import Path
import subprocess
import sys
import unittest

PAYLOAD = Path(__file__).resolve().parents[1] / "railterms_education" / "payload"
sys.path.insert(0, str(PAYLOAD))
import card_demo as cd
import candidate_navigation as nav

class SemanticDistinctions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = cd.load_cards()

    def result(self, query):
        return cd.lookup_cards(self.cards, query)

    def test_service_quality_scope(self):
        generic = self.result("服务质量")
        rail = self.result("铁路旅客运输服务质量")
        self.assertEqual([i["card_id"] for i in generic["items"]], ["10.12677/ojtt.2023.122014#term-service-quality"])
        self.assertIn("仅限地铁研究语境", generic["notice"])
        self.assertIn("不应当作铁路旅客运输服务质量", generic["items"][0]["distinction"])
        self.assertEqual([i["card_id"] for i in rail["items"]], ["CN-QUAL-04"])
        self.assertEqual(rail["notice"], cd.NOTICE)

    def test_electronic_ticket_invoice_distinctions(self):
        for q, cid, other in (("铁路电子客票","CN-PAX-14","电子发票"),
                               ("电子发票（铁路电子客票）","CN-PUB-05","电子乘车车票")):
            r = self.result(q)
            self.assertEqual([c["card_id"] for c in r["items"]], [cid])
            self.assertIn(other, r["items"][0]["distinction"])

    def test_distance_and_passenger_count_distinctions(self):
        for q, cid, cue in (("旅客平均行程","CN-PAXMETRIC-01","铁路旅客平均运距"),
                            ("铁路旅客平均运距","10.3390/su18126037#term-average-transport-distance","旅客平均行程"),
                            ("铁路客运量","CN-CORE-14","始发旅客人数")):
            r = self.result(q)
            self.assertEqual([c["card_id"] for c in r["items"]], [cid])
            self.assertIn(cue, r["items"][0]["distinction"])

    def test_no_new_unverified_short_forms(self):
        for q in ("电子客票","电子发票","客运量","铁路旅客发送量","旅客平均运距","铁路旅客平均行程","铁路运输服务质量","行李包裹周转量"):
            self.assertEqual(self.result(q), {"status":"NOT_FOUND","notice":cd.NOTICE,"items":[]}, q)
    
    def test_help_and_fixed_load(self):
        r = subprocess.run([sys.executable, str(PAYLOAD/"card_demo.py"), "--help"], capture_output=True, check=True)
        self.assertNotIn("464".encode(), r.stdout)
        self.assertEqual(len(nav.load_fixed_cards()), 497)
