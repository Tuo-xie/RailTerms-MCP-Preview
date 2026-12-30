"""Independent reproduction of reported natural-query failures, not blind model scores."""
import sys
import unittest
from pathlib import Path
PAYLOAD = Path(__file__).resolve().parents[1] / 'railterms_education' / 'payload'
sys.path.insert(0, str(PAYLOAD))
from candidate_navigation import Navigator, load_fixed_cards

class NaturalQueryRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nav = Navigator(load_fixed_cards())
    def check(self,q,status,ids=(),context=False):
        r=self.nav.search(q,context)
        self.assertEqual(r['status'],status,(q,r['reason']))
        self.assertEqual({i['card_id'] for i in r['items']},set(ids),q)
        for i in r['items']:
            self.assertNotIn('explanation',i)
            self.assertNotIn('distinction',i)
    def test_mobile_hyphen_boundaries(self):
        for joiner in ("-", "\u2010", "\u2011", "\uff0d"):
            for phrase in ("passenger", "freight train", "rail tourism"):
                with self.subTest(joiner=ascii(joiner), phrase=phrase):
                    status = "CLARIFY" if joiner != "-" or phrase == "rail tourism" else "NOT_FOUND"
                    self.check("non" + joiner + phrase, status, context=True)
            self.check("freight car" + joiner + "like", "NOT_FOUND" if joiner == "-" else "CLARIFY", context=True)
        self.check("HIGH-SPEED RAIL", "LEXICAL_CANDIDATE", ("Q211382",), True)

    def test_realistic_positive_questions(self):
        self.check('地铁站厅和月台有什么区别？','MULTIPLE_CANDIDATES',('CN-INFO-05','Q325358'))
        self.check('高铁春运是什么意思？','LEXICAL_CANDIDATE',('CN-PAX-18',))
        self.check('轨道电路是不是很重要？','LEXICAL_CANDIDATE',('10.12677/ojtt.2021.105041#term-track-circuit',),True)
        self.check('城轨站厅是什么？','LEXICAL_CANDIDATE',('CN-INFO-05',))
    def test_negative_and_nonconcept_intents(self):
        for q in ('铁路里的应答器不用查。','铁路里的应答器无需查。','铁路里的应答器不必查。','是不是不查轨道电路？','我说的不是轨道电路','铁路受电弓该怎样维修？','铁路受电弓如何维修？','铁路受电弓怎么维修？','中国铁路课程里的 CAPEX 是不是本国审定词？','铁路运输服务质量是什么？','医疗领域高铁春运','高铁春运站点','地铁站厅不是月台'):
            self.check(q,'CLARIFY',context=True)
    def test_railway_question_vs_exclusion(self):
        for context in (False, True):
            self.check('“运单”是不是铁路标准里的正式定义？','LEXICAL_CANDIDATE',('Q561929',),context)
            self.check('我说的不是铁路客车。','CLARIFY',context=context)
            self.check('“运单”是不是铁路术语？不要查运单。','CLARIFY',context=context)

    def test_existing_source_boundaries(self):
        self.check('铁路站台','LEXICAL_CANDIDATE',('Q325358',))
        self.check('铁路车票','LEXICAL_CANDIDATE',('Q15306266',))
        self.check('站台','CLARIFY')
