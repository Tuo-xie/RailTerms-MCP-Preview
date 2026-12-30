import copy
import json
from pathlib import Path
import unittest
from railterms_education import standards as st

class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=st._load_index()
        cls.row=copy.deepcopy(cls.index.records["CN-CORE-01"][0])
    def invalid(self, change):
        row=copy.deepcopy(self.row);change(row)
        with self.assertRaises(ValueError):
            st.validate_records([row], self.index.by_id)
    def test_fields(self):
        self.invalid(lambda r:r.update(body="unreviewed text"))
        self.invalid(lambda r:r.pop("title"))
    def test_name(self):
        self.invalid(lambda r:r.update(term_zh="wrong"))
        self.invalid(lambda r:r.update(term_id="CN-FAKE-99"))
    def test_dates(self):
        self.invalid(lambda r:r.update(published="2026-02-30"))
        self.invalid(lambda r:r.update(checked_at="2026-1-1"))
        self.invalid(lambda r:r.update(effective="2017-01-01"))
        self.invalid(lambda r:r.update(repealed="2020-01-01"))
    def test_url(self):
        for url in ["http://std.samr.gov.cn/foo","https://std.samr.gov.cn.evil.example/a",
                    "https://other@std.samr.gov.cn/foo","https://std.samr.gov.cn:444/foo",
                    "https://std.samr.gov.cn/foo\n"]:
            self.invalid(lambda r:r.update(source_urls=[url]))
    def test_rights_and_relation(self):
        self.invalid(lambda r:r.update(rights_basis="CC0"))
        self.invalid(lambda r:r.update(rights_basis="OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE"))
        self.invalid(lambda r:r.update(relation="STANDARD_DEFINITION"))
        self.invalid(lambda r:r.update(locator="unreviewed section"))
    def test_duplicate(self):
        with self.assertRaises(ValueError):st.validate_records([self.row,self.row],self.index.by_id)
        self.invalid(lambda r:r.update(amendments=[{"announcement":"x","url":"https://www.nra.gov.cn/x","date":None,"text":"bad"}]))
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=st._pairs)
    def test_complete_data(self):
        self.assertEqual(len(self.index.by_id),497)
        self.assertEqual(len(self.index.records),235)
        self.assertEqual(sum(map(len,self.index.records.values())),343)
    def test_container_word_only(self):
        item, = self.index.lookup("Q187956")["items"]
        self.assertEqual(item["reference_code"], "交运发〔2023〕116号")
        self.assertEqual(item["relation"], "EXACT_WORD_FORM")
        self.assertEqual(item["locator"], "二、主要任务（四）第1点末句，并列首项")
        self.assertEqual(item["status_at_check"], "UNKNOWN")
        self.assertTrue(all(r["relation"] == "TOPIC_RELATED" for r in self.index.records["Q561929"]))
    def test_ambiguity(self):
        r=copy.deepcopy(self.row);r["term_id"]="A";r["term_zh"]="同名"
        ix=st.AssociationIndex([{"card_id":"A","zh_display":"同名"},{"card_id":"B","zh_display":"同名"}],[r])
        self.assertEqual(ix.lookup("同名")["status"],"AMBIGUOUS")
        self.assertEqual(ix.lookup("A")["status"],"STANDARD_REFERENCES")
    def test_future_and_historical(self):
        d=self.index.lookup("CN-CORE-13","2027-01-01")
        self.assertTrue(all(x["stale"] and x["status_as_of"]=="UNKNOWN" for x in d["items"]))
        d=self.index.lookup("CN-CORE-13","2026-01-01")
        r={x["reference_code"]:x for x in d["items"]}
        self.assertEqual(r["GB/T 3314-2006"]["status_as_of"],"REPEALED")
        self.assertEqual(r["TB/T 3488-2017"]["status_as_of"],"UNKNOWN")
    def test_query(self):
        for q,t in [("",None),("轨枕\n",None),("x"*181,None),("轨枕","2027-02-30"),("轨枕","2027-1-1")]:
            self.assertEqual(self.index.lookup(q,t)["status"],"INVALID_QUERY")
        self.assertEqual(self.index.lookup("月台")["status"],"NO_REFERENCES")
        self.assertEqual(self.index.lookup("无此铁路专名ABC")["status"],"NOT_FOUND")
        self.assertEqual(self.index.lookup("sleepers")["status"],"NOT_FOUND")
    def test_amendments(self):
        ix=self.index
        a=ix.lookup("CN-CORE-04")["items"]
        self.assertTrue(any(x["amendments"] and x["status_as_of"]=="PARTIALLY_REVISED" for x in a))
        r=ix.lookup("CN-INFO-05");self.assertTrue(any(x["status_as_of"]=="NOT_YET_EFFECTIVE" for x in r["items"]))

if __name__=="__main__":unittest.main()
