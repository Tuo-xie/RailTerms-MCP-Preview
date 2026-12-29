"""Synthetic boundary and source-integrity checks for independent related words."""
import copy,hashlib,json,runpy,sys,tempfile,unittest,shutil,subprocess,os
from pathlib import Path
PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo
from candidate_navigation import Navigator,RELATED_FILE,RELATED_SHA
class RelatedChineseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=card_demo.load_cards();cls.nav=Navigator(cls.cards)
        cls.byid={c["card_id"]:c for c in cls.cards}
    def test_related_words_only(self):
        for word,cid in (("车票","Q15306266"),("站台","Q325358")):
            for q,context in ((word,True),("铁路术语："+word,False),("铁路"+word,False),("中国铁路术语："+word,False)):
                r=self.nav.search(q,context)
                self.assertEqual(r["status"],"LEXICAL_CANDIDATE",(q,r))
                self.assertEqual(len(r["items"]),1)
                item=r["items"][0];old=self.byid[cid]
                self.assertEqual(item["card_id"],cid)
                self.assertEqual(item["evidence_label"],"RELATED_WORD_FORM_ONLY")
                self.assertEqual(item["independent_related_chinese"]["query_word_form"],word)
                self.assertEqual(item["independent_related_chinese"]["source_url"],"https://xzfg.moj.gov.cn/front/law/detail?LawID=364")
                self.assertIn("不是原卡正式词形、规范同义或审定对译",r["reason"])
                for k in ("zh_display","en_original","source_license","source_links","scope","zh_name_basis","attribution_and_changes"):
                    self.assertEqual(item[k],old[k])
                self.assertNotIn("explanation",item);self.assertNotIn("distinction",item)
            self.assertEqual(self.nav.search(word)["status"],"CLARIFY")
            self.assertEqual(card_demo.lookup_cards(self.cards,word)["status"],"NOT_FOUND")
            for q in ("英国铁路术语："+word,"欧盟铁路术语："+word,"公交"+word,"铁路术语：公交"+word,"铁路术语：不要查"+word,"铁路术语："+word+"操作步骤","铁路术语："+word+"如何维修","铁路术语："+word+"和铁路车站","铁路领域的"+word+"是什么"):
                r=self.nav.search(q,True)
                self.assertFalse(any("independent_related_chinese" in i for i in r["items"]),(q,r))
        for q in ("火车票","train ticket","月台","railway platform"):
            r=self.nav.search("铁路术语："+q)
            self.assertEqual(r["status"],"LEXICAL_CANDIDATE")
            self.assertNotIn("independent_related_chinese",r["items"][0])
    def test_quality_guard(self):
        for q in ("铁路客运服务质量","中国铁路客运服务质量","铁路服务质量","铁路运输服务质量","铁路货运服务质量","铁路客运的服务质量","中国铁路的客运服务质量","铁路领域服务质量","铁路行业的旅客运输服务质量","铁路旅客服务质量","铁路货物服务质量","铁路客运中的服务质量","铁路客运领域服务质量","铁路客运：服务质量","铁道客运服务质量","铁路运输企业服务质量","铁路客运服务质量与地铁服务质量","铁路客运服务质量如何施工"):
            r=self.nav.search(q)
            self.assertEqual(r["status"],"CLARIFY",(q,r))
            self.assertFalse(r["items"])
            self.assertIn("铁路旅客运输服务质量",r["reason"])
        for q,cid in (("铁路旅客运输服务质量","CN-QUAL-04"),("铁路货物运输服务质量","CN-QUAL-05"),("铁路运输服务质量调查","CN-QUAL-03"),("铁路运输服务质量争议","CN-QUALDIS-01")):
            r=self.nav.search(q)
            self.assertEqual(r["status"],"LEXICAL_CANDIDATE")
            self.assertEqual([x["card_id"] for x in r["items"]],[cid])
        self.assertEqual(self.nav.search("铁路术语：服务质量")["items"][0]["card_id"],"10.12677/ojtt.2023.122014#term-service-quality")
    def test_related_resource_tamper_and_missing(self):
        self.assertEqual(hashlib.sha256((PAYLOAD/RELATED_FILE).read_bytes()).hexdigest(),RELATED_SHA)
        for tamper in (False,True):
            with tempfile.TemporaryDirectory() as tmp:
                dest=Path(tmp)/"payload";shutil.copytree(PAYLOAD,dest)
                f=dest/RELATED_FILE
                if tamper:f.write_bytes(f.read_bytes()+b" ")
                else:f.unlink()
                result=subprocess.run([sys.executable,str(dest/"candidate_navigation.py"),"--find","铁路术语：车票"],cwd=tmp,capture_output=True,text=True,encoding="utf-8")
                self.assertEqual(result.returncode,2)
                self.assertEqual(json.loads(result.stdout)["status"],"DATA_ERROR")
if __name__=="__main__":unittest.main()
