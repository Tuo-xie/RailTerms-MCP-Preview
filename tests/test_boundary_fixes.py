"""Independent review regressions; no expanded aliases or standard-English index."""
from pathlib import Path
import copy
import sys
import unittest
import subprocess

PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo as cd
import candidate_navigation as nav
from railterms_education import standards as st

class BoundaryFixes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=cd.load_cards()
        cls.nav=nav.Navigator(cls.cards)
        cls.index=st._load_index()

    def test_broad_left_and_right_noun_modifiers(self):
        for q in ("third rail","guard rail","light rail","conductor rail","commuter passenger","rail replacement bus","passenger flow"):
            r=self.nav.search("railway terminology: "+q)
            self.assertEqual(r["status"],"CLARIFY",q)
            self.assertEqual(r["items"],[],q)

    def test_valid_exact_and_ordinary_query_cues(self):
        for q,cid in (("rail","Q633423"),("what is rail","Q633423"),("what does rail mean","Q633423"),
                      ("explain passenger","Q319604"),("the passenger","Q319604"),("commuter rail","Q1412403"),
                      ("high-speed rail","Q211382"),("passenger railroad car","Q753779")):
            r=self.nav.search("railway terminology: "+q)
            self.assertEqual([i["card_id"] for i in r["items"]],[cid],q)
        r=self.nav.search("railway terminology: compare rail and passenger")
        self.assertEqual({i["card_id"] for i in r["items"]},{"Q633423","Q319604"})

    def test_standard_editorial_name_and_casefold_id(self):
        for q,cid in (("城市轨道交通传输系统","CN-INFO-02"),("铁路车站广播系统","CN-INFO-04"),
                      ("城市轨道交通动车","CN-VEH-03"),("动车组拖车","CN-VEH-04"),("cn-core-01","CN-CORE-01")):
            r=self.index.lookup(q);ref=self.index.lookup(cid)
            self.assertEqual(r["status"],"STANDARD_REFERENCES",q)
            self.assertEqual(r["term_id"],cid)
            self.assertEqual(r["items"],ref["items"])
        for q in ("Ballastless Track","main line","freight turnover","rail"):
            self.assertEqual(self.index.lookup(q)["status"],"NOT_FOUND",q)

    def test_standard_ambiguity_after_stripping_suffix_or_folding_id(self):
        row=copy.deepcopy(self.index.records["CN-CORE-01"][0])
        row.update(term_id="X",term_zh="例词（中文教学限定）")
        index=st.AssociationIndex([{"card_id":"X","zh_display":"例词（中文教学限定）"},
                                  {"card_id":"x","zh_display":"例词"},
                                  {"card_id":"Y","zh_display":"X"}],[row])
        self.assertEqual(index.lookup("例词")["candidate_ids"],["X","x"])
        self.assertEqual(index.lookup("x")["candidate_ids"],["X","x"])
        self.assertEqual(index.lookup("X")["candidate_ids"],["X","Y","x"])
        self.assertEqual(index.lookup("例词（中文教学限定）")["term_id"],"X")

    def test_invalid_exact_and_standard_inputs(self):
        for q in (None,13,{},[], "轨枕\n","轨枕\x00","轨枕\u200b","x"*1001):
            r=cd.lookup_cards(self.cards,q)
            self.assertEqual(r["status"],"INVALID_QUERY",repr(q));self.assertEqual(r["items"],[])
        for q in ("  轨枕  "," cn-core-01 "):
            self.assertEqual(cd.lookup_cards(self.cards,q)["items"][0]["card_id"],"CN-CORE-01")
        for q in (None,13,{},[],"轨枕\n","轨枕\x00"," "*181+"轨枕","x"*181):
            self.assertEqual(self.index.lookup(q)["status"],"INVALID_QUERY")
        r=subprocess.run([sys.executable,"-m","railterms_education.standards","--look","轨枕"],capture_output=True)
        self.assertEqual(r.returncode,2);self.assertFalse(r.stdout)

if __name__=="__main__":unittest.main()
