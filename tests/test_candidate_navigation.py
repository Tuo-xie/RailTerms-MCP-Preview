"""Synthetic development checks; not a held-out benchmark."""
import asyncio
import copy
import json
import subprocess
import shutil
import tempfile
import sys
import unittest
from pathlib import Path
PAYLOAD = Path(__file__).resolve().parents[1] / "railterms_education" / "payload"
sys.path.insert(0, str(PAYLOAD))
import card_demo
from candidate_navigation import Navigator, load_fixed_cards

CIRCUIT="10.12677/ojtt.2021.105041#term-track-circuit"
BALISE="10.12677/ojtt.2021.103021#term-balise"
PANTO="10.12677/dsc.2025.143025#term-pantograph"
BOGIE_FRAME="10.12677/met.2023.123033#term-bogie-frame"
BOGIE="10.12677/met.2023.123033#term-bogie"

class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=load_fixed_cards();cls.nav=Navigator(cls.cards)
    def check(self,q,status,ids=(),context=False):
        r=self.nav.search(q,context)
        self.assertEqual(r["status"],status,(q,r["reason"],[i["card_id"] for i in r["items"]]))
        self.assertEqual(set(i["card_id"] for i in r["items"]),set(ids))
        self.assertEqual(len(r["items"]),len(ids))
        for c in r["items"]:
            self.assertTrue(c["source_links"]);self.assertTrue(c["scope"]);self.assertTrue(c["matches"])
            self.assertNotIn("explanation",c);self.assertNotIn("distinction",c)
            self.assertIn(c["evidence_label"],["LITERAL_EXACT_QUERY","LITERAL_EMBEDDED","LITERAL_LOCAL_BOUNDARY"])
        return r
    def test_natural_cn_1(self):
        self.check("我在铁路课堂里听到轨道电路这个名称，复习时想了解课本所指的大概范围。","LEXICAL_CANDIDATE",[CIRCUIT])
    def test_natural_cn_2(self):
        self.check("突然想起老师课上讲过应答器，我打算在笔记本中添加一个知识卡。","LEXICAL_CANDIDATE",[BALISE],True)
    def test_natural_cn_3(self):
        self.check("关于受电弓这个部件，能不能先给我一个合适的课程词形导航，以后我再看资料？","LEXICAL_CANDIDATE",[PANTO],True)
    def test_natural_cn_4(self):
        self.check("铁路车辆专业有一节讨论车内噪声，我想把这节的术语整理进复习列表。","LEXICAL_CANDIDATE",["10.12677/ojav.2022.102004#term-interior-noise"])
    def test_short_han(self):
        self.check("老师说轮对这个名称我可以先记下来，以后学习其它内容。","LEXICAL_CANDIDATE",["Q1771137"],True)
    def test_short_substring(self):
        self.check("我在铁路课程提到轮对称重仪这个新名称。","CLARIFY")
    def test_mixed_han_latin(self):
        self.check("我在铁路英语课遇到了Pantograph这个英文名称，希望找相关词形。","LEXICAL_CANDIDATE",[PANTO])
    def test_natural_en(self):
        self.check("During our railway class the lecturer mentioned track circuit and I would like to locate the source card before reading more.","LEXICAL_CANDIDATE",[CIRCUIT])
    def test_latin_unicode_boundaries(self):
        for q in ["railway terminology: xbalise","railway terminology: ébalise","railway terminology: baliseé","railway terminology: balise-foo","railway terminology: foo_balise"]:
            self.check(q,"NOT_FOUND")
    def test_nested(self):
        r=self.check("我们铁路课程讨论转向架构架以及应答器这两个概念，想整理词形。","MULTIPLE_CANDIDATES",[BOGIE_FRAME,BALISE])
        self.assertNotIn(BOGIE,[i["card_id"] for i in r["items"]])
    def test_multi_nested_en(self):
        self.check("In my railway class, bogie frame and bogie were both mentioned.", "MULTIPLE_CANDIDATES",[BOGIE_FRAME,BOGIE])
    def test_bilingual_dedupe(self):
        self.check("我们铁路课堂讲到受电弓，也就是 Pantograph 这个名称。","LEXICAL_CANDIDATE",[PANTO])
    def test_source_expansion(self):
        r=self.check("英国铁路课程的阅读材料提到了 Capital expenditure，我想核对来源。","LEXICAL_CANDIDATE",["GB-ORR-capex"])
        self.assertEqual(r["items"][0]["source_region"],"GB")
    def test_contextual_english_original(self):
        self.check("In a railway reading I found Automatic Train Supervision. Which source card has this literal wording?","LEXICAL_CANDIDATE",["10.12677/ojtt.2021.103021#term-automatic-train-supervision-ats"])
    def test_generic_without_context(self):
        self.check("关于供应链我想做个笔记。","CLARIFY")
    def test_generic_with_context(self):
        self.check("关于供应链我想做个笔记。","LEXICAL_CANDIDATE",["10.3390/logistics5010011#term-supply-chain"],True)
    def test_out_domain_overrides_context(self):
        self.check("临床医学文章提到了感知质量，我想了解词义。","CLARIFY",context=True)
    def test_negation(self):
        self.check("铁路专业复习：不要查应答器。","CLARIFY")
        self.check("Railway notes: do not mention track circuit.","CLARIFY")
    def test_region_conflict(self):
        self.check("中国铁路课程里的 CAPEX 是不是本国审定词？","CLARIFY")
    def test_safety_boundary(self):
        self.check("铁路专业：受电弓怎么维修？","CLARIFY")
        self.check("How to bypass a track circuit on a railway?","CLARIFY")
    def test_unknown(self):
        self.check("铁路课程里提过星际离子驱动核心这个词。","NOT_FOUND")
    def test_no_invented_alias(self):
        self.check("铁路专业里 pkm 是什么？","NOT_FOUND")
    def test_single_broad_english(self):
        self.check("Railway literature about rail replacement bus usage.","CLARIFY")
    def test_short_generic(self):
        self.check("为铁路课堂整理月台的概念卡。","LEXICAL_CANDIDATE",["Q325358"])
    def test_explicit_exact_rail_context(self):
        r=self.check("应答器","LEXICAL_CANDIDATE",[BALISE],True)
        self.assertEqual(r["items"][0]["evidence_label"],"LITERAL_EXACT_QUERY")
    def test_same_span_ambiguity_synthetic(self):
        a=next(c for c in self.cards if c["card_id"]==BALISE)
        b=copy.deepcopy(a);b["card_id"]="SYNTHETIC"
        r=Navigator([a,b]).search("我在铁路课上听到应答器。")
        self.assertEqual(r["status"],"AMBIGUOUS_CANDIDATES")
        self.assertEqual({i["card_id"] for i in r["items"]},{BALISE,"SYNTHETIC"})
    def test_invalid(self):
        self.check("", "NOT_FOUND")
        self.check("铁"*1001,"INVALID_QUERY")
    def test_exact_is_unchanged(self):
        self.assertEqual(len(self.cards),459)
        self.assertEqual(card_demo.lookup_cards(self.cards,"轨道电路")["status"],"EDUCATION_CARD")
        self.assertEqual(card_demo.lookup_cards(self.cards,"我想了解轨道电路")["status"],"NOT_FOUND")
    def test_actual_cli(self):
        r=subprocess.run([sys.executable,"-B",str(PAYLOAD / "candidate_navigation.py"),"--find","我在铁路课上听到轨道电路"],check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(r.stdout)["items"][0]["card_id"],CIRCUIT)
    def test_candidate_limit(self):
        self.check("铁路课堂里同时讲了火车票、铁路客车、旅客列车、货物列车、卧铺车、等候室、高速铁路、城际铁路、通勤铁路。","CLARIFY")
    def test_paraphrase_without_surface(self):
        self.check("铁路课程中有一种装置能从架空供电线路获得电能。","NOT_FOUND")
    def test_all_eu_legal_or_statistical_cards(self):
        eu=[c for c in self.cards if c.get("source_region")=="EU"]
        self.assertEqual(len(eu),34)
        for c in eu:
            with self.subTest(card=c["card_id"]):
                result=self.nav.search("EU railway terminology: "+c["en_original"])
                self.assertEqual(result["status"],"LEXICAL_CANDIDATE")
                self.assertEqual([i["card_id"] for i in result["items"]],[c["card_id"]])
                self.assertEqual(result["items"][0]["source_region"],"EU")
                self.assertEqual(result["items"][0]["source_license"],"EUR-Lex legal-document reuse")
                self.assertEqual(result["items"][0]["license_url"],"https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en")
                self.assertTrue(result["items"][0]["source_locator"])
                self.assertNotIn("explanation",result["items"][0])
                self.assertEqual(card_demo.lookup_cards(self.cards,c["card_id"])["status"],"EDUCATION_CARD")

    def test_new_eu_all_bare_chinese_and_gate(self):
        new = self.cards[135:155]
        self.assertEqual(len(new),20)
        for card in new:
            with self.subTest(card=card["card_id"]):
                bare=card["zh_display"].removesuffix("（中文编辑拟称）")
                self.check("欧盟铁路术语："+bare,"LEXICAL_CANDIDATE",[card["card_id"]])
                for term in (bare,card["en_original"]):
                    result=self.nav.search("铁路术语："+term,True)
                    self.assertFalse(any(i.get("source_region")=="EU" for i in result["items"]))
        self.check("EU railway terminology: operator of service facility","LEXICAL_CANDIDATE",["EU-2012-34-3-12"])
        self.check("EU railway terminology: competent local authority and competent authority","MULTIPLE_CANDIDATES",["EU-2007-1370-2-c","EU-2007-1370-2-b"])
        self.check("EU railway terminology: direct award","NOT_FOUND")
        self.check("EU railway terminology: general rule","NOT_FOUND")
        self.check("EU railway terminology: value","NOT_FOUND")
        self.check("中国和欧盟铁路术语：licence","CLARIFY")
        self.check("UK and EU railway terminology: reasonable profit","CLARIFY")
        self.check("EU railway terminology: medical licence","CLARIFY")
        self.check("EU railway terminology: licence? not the licensing authority","CLARIFY")

    def test_eu_gate_not_implicitly_rail_context(self):
        for term in ("journey","reservation","transit","station manager","ticket vendor"):
            self.check("铁路术语："+term,"NOT_FOUND",context=True)
            self.assertEqual(card_demo.lookup_cards(self.cards,term)["status"],"EDUCATION_CARD")
        self.check("中国铁路里 journey 的意思？","NOT_FOUND",context=True)

    def test_eu_marker_boundaries(self):
        self.check("railway terminology: neutral journey","NOT_FOUND")
        self.check("railway terminology: EUREKA reservation","NOT_FOUND")
        self.check("europa rail transit","CLARIFY")

    def test_eu_chinese_and_english_marker(self):
        self.check("欧盟铁路术语：铁路旅客行程","LEXICAL_CANDIDATE",["EU-2021-782-3-11"])
        self.check("European Union railway terminology: journey","LEXICAL_CANDIDATE",["EU-2021-782-3-11"])

    def test_eu_dual_jurisdiction(self):
        self.check("中国铁路和欧盟 railway journey","CLARIFY",context=True)
        self.check("UK and EU railway terminology: transit","CLARIFY",context=True)
        self.check("EU railway terminology: Capital expenditure","CLARIFY",context=True)
        self.check("EU railway terminology: ATS","CLARIFY",context=True)

    def test_source_specific_declared_abbr(self):
        for text,cid in (("ATS","10.12677/ojtt.2021.103021#term-automatic-train-supervision-ats"),
                         ("AFC","10.12677/csa.2021.114094#term-automatic-fare-collection-afc")):
            got=self.check(text,"LEXICAL_CANDIDATE",[cid],True)
            self.assertEqual(got["items"][0]["en_source_abbreviation"],text)
            self.assertEqual(got["items"][0]["matches"][0]["matched_field"],"en_source_abbreviation")
            self.assertIn("城轨",got["items"][0]["scope"])
            self.assertEqual(card_demo.lookup_cards(self.cards,text)["status"],"EDUCATION_CARD")
            self.check(text,"CLARIFY")
            self.check("railway terminology: pre-"+text,"NOT_FOUND")
            self.check("railway terminology: "+text+"x","NOT_FOUND")
            self.check("railway terminology: _"+text,"NOT_FOUND")

    def test_tenth_cn_literals_and_overlap(self):
        new=self.cards[155:172]
        self.assertEqual(len(new),17)
        for card in new:
            with self.subTest(card=card["card_id"]):
                bare=card["zh_display"]
                for suffix in ("（中文编辑拟称）","（中文教学限定）"):bare=bare.removesuffix(suffix)
                for query in (bare,card["en_original"]):
                    result=self.check(query,"LEXICAL_CANDIDATE",[card["card_id"]],True)
                    self.assertEqual(result["items"][0]["source_region"],"CN")
                    self.assertTrue(result["items"][0]["scope"].startswith("中国原刊"))
                    self.assertEqual(result["items"][0]["source_license"],"CC-BY-4.0")
                    self.assertNotIn("explanation",result["items"][0])
        self.check("铁路术语：公铁联运最后一公里配送及公铁联运",
                   "MULTIPLE_CANDIDATES",["10.12677/mos.2025.141052#term-last-kilometer-distribution",
                                          "10.12677/mos.2025.141110#term-rail-road-intermodal-transportation"])
        self.check("铁路术语：公铁联运场站","LEXICAL_CANDIDATE",["10.3390/su11082383#term-rail-truck-intermodal-terminal"])
        self.check("铁路术语：服务质量","LEXICAL_CANDIDATE",["10.12677/ojtt.2023.122014#term-service-quality"])
        self.check("railway terminology: Empty Container Dispatching","NOT_FOUND")
        self.check("railway terminology: rail-truck intermodal terminal","NOT_FOUND")
        self.check("service quality","CLARIFY")
        self.check("transportation organization","CLARIFY")
        self.check("EU railway terminology: service quality","CLARIFY")
        self.check("UK railway terminology: Transportation accessibility","CLARIFY")
        self.check("临床医学文章讨论服务质量","CLARIFY",context=True)
        self.check("铁路课堂：不要查空箱调运","CLARIFY")
        self.check("铁路专业课堂提到一种把不同地方运输资源协调起来的活动","NOT_FOUND")

    def test_cn_official_chinese_only(self):
        new=self.cards[172:200]
        self.assertEqual(len(new),28)
        for card in new:
            with self.subTest(card=card["card_id"]):
                query=card["zh_display"]
                r=self.check(query,"LEXICAL_CANDIDATE",[card["card_id"]],True)
                self.assertEqual(r["items"][0]["en_original"],"")
                self.assertEqual(r["items"][0]["en_verification_status"],"UNVERIFIED_OFFICIAL_ENGLISH")
                self.assertEqual(r["items"][0]["concept_evidence"],card["concept_evidence"])
                self.assertEqual(r["items"][0]["source_region"],"CN")
                self.assertNotIn("explanation",r["items"][0])
                self.check("英国铁路术语："+query,"CLARIFY")
                self.check("欧盟铁路术语："+query,"CLARIFY")
                if card["card_id"].startswith(("CN-F-","CN-P-")):
                    self.check(query,"CLARIFY")
        for q in ("—","unknown","UNVERIFIED_OFFICIAL_ENGLISH","CN-F-02"):
            self.check(q,"NOT_FOUND",context=True)
        self.check("铁路术语：货物接续运输及货物直通运输","MULTIPLE_CANDIDATES",["CN-F-13","CN-F-12"])
        self.check("铁路课堂：不要查退票","CLARIFY")

    def test_core_source_forms_and_nested(self):
        new=self.cards[200:214]
        self.assertEqual(len(new),14)
        for card in new:
            with self.subTest(card=card["card_id"]):
                queries=[card["zh_display"]]+([card["en_original"]] if card["en_original"] else [])
                for query in queries:
                    r=self.check(query,"LEXICAL_CANDIDATE",[card["card_id"]],True)
                    self.assertEqual(r["items"][0]["en_verification_status"],card["en_verification_status"])
                    self.assertEqual(r["items"][0]["source_publication_doi"],card["source_publication_doi"])
                    self.assertNotIn("explanation",r["items"][0])
                self.check("英国铁路术语："+card["zh_display"],"CLARIFY")
                self.check("欧盟铁路术语："+card["zh_display"],"CLARIFY")
        self.check("铁路术语：双块式无砟轨道","LEXICAL_CANDIDATE",["10.12677/ojtt.2022.116046#term-double-block-ballastless-track"])
        self.check("铁路术语：无砟轨道","LEXICAL_CANDIDATE",["CN-CORE-04"])
        self.check("铁路术语：双块式无砟轨道与无砟轨道","MULTIPLE_CANDIDATES",["10.12677/ojtt.2022.116046#term-double-block-ballastless-track","CN-CORE-04"])
        for q in ("—","unknown","UNVERIFIED_RESEARCH_ENGLISH","SOURCE_RESEARCH_WORD_FORM",""):
            self.check(q,"NOT_FOUND",context=True)

    def test_info_source_forms_and_scope(self):
        new=self.cards[214:224]
        self.assertEqual(len(new),10)
        for card in new:
            with self.subTest(card=card["card_id"]):
                bare=card["zh_display"].removesuffix("（中文教学限定）")
                for query in [bare]+([card["en_original"]] if card["en_original"] else []):
                    r=self.check(query,"LEXICAL_CANDIDATE",[card["card_id"]],True)
                    self.assertEqual(r["items"][0]["en_verification_status"],card["en_verification_status"])
                    self.assertNotIn("explanation",r["items"][0])
                if card["en_original"]: self.check(card["en_original"],"CLARIFY")
                self.check("英国铁路术语："+bare,"CLARIFY")
                self.check("欧盟铁路术语："+bare,"CLARIFY")
        for q in ("通信系统","传输系统","广播系统","—","unknown","UNVERIFIED_RESEARCH_ENGLISH","UNVERIFIED_OFFICIAL_ENGLISH"):
            self.check(q,"NOT_FOUND",context=True)
        self.check("铁路术语：无线通信系统","LEXICAL_CANDIDATE",["10.12677/hjwc.2020.105006#term-wireless-communication-system"])
        self.check("铁路术语：Wireless Communication System","LEXICAL_CANDIDATE",["10.12677/hjwc.2020.105006#term-wireless-communication-system"])
        self.check("铁路术语：地铁服务质量","LEXICAL_CANDIDATE",["10.12677/ojtt.2023.122014#term-service-quality"])
        self.check("铁路术语：通信系统和广播系统","NOT_FOUND")

    def test_vehicle_stat_track_sources_and_scope(self):
        new=self.cards[224:243]
        self.assertEqual(len(new),19)
        for card in new:
            with self.subTest(card=card["card_id"]):
                bare=card["zh_display"].removesuffix("（中文教学限定）")
                for query in [bare]+([card["en_original"]] if card["en_original"] else []):
                    r=self.check(query,"LEXICAL_CANDIDATE",[card["card_id"]],True)
                    self.assertEqual(r["items"][0]["en_verification_status"],card["en_verification_status"])
                    self.assertNotIn("explanation",r["items"][0])
                self.check("英国铁路术语："+bare,"CLARIFY")
                self.check("欧盟铁路术语："+bare,"CLARIFY")
        for q in ("动车","拖车","EMU","motor car","trailer","UNVERIFIED_OFFICIAL_ENGLISH","UNVERIFIED_RESEARCH_ENGLISH","10.12677/ojtt.2023.123023"):
            self.check(q,"NOT_FOUND",context=True)
        self.check("公路汽车拖车","CLARIFY",context=True)
        self.check("如何维修轨道板","CLARIFY",context=True)
        self.check("铁路术语：动车组拖车","LEXICAL_CANDIDATE",["CN-VEH-04"])
        self.check("铁路术语：动力集中型内燃动车组","LEXICAL_CANDIDATE",["CN-VEH-08"])
        self.check("铁路术语：货运总周转量","LEXICAL_CANDIDATE",["CN-STAT-05"])
        self.check("铁路术语：铁路货运量","LEXICAL_CANDIDATE",["CN-STAT-01"])

    def test_infra_bridge_freight_scope(self):
        new=self.cards[243:267]
        self.assertEqual(len(new),24)
        for c in new:
            for q in [c["zh_display"]]+([c["en_original"]] if c["en_original"] else []):
                item=self.check(q,"LEXICAL_CANDIDATE",[c["card_id"]],True)["items"][0]
                self.assertEqual(item["en_verification_status"],c["en_verification_status"])
                self.assertEqual(item["source_license"],c["source_license"])
            self.check("欧盟铁路术语："+c["zh_display"],"CLARIFY")
            self.check("英国铁路术语："+c["zh_display"],"CLARIFY")
        for q in ("Fastener System","Arrival-Departure Tracks","main beam","vault","bridge piers"):
            self.check(q,"NOT_FOUND",context=True)
        self.check("铁路术语：正线与岔线","MULTIPLE_CANDIDATES",["CN-INFRA-01","CN-INFRA-02"])
        self.check("铁路术语：标准轨距","LEXICAL_CANDIDATE",["CN-INFRA-03"])
        self.check("铁路术语：轨道扣件系统","LEXICAL_CANDIDATE",["CN-INFRA-08"])
        self.check("铁路术语：铁水联运","LEXICAL_CANDIDATE",["CN-LOG-05"])
        self.check("铁路术语：鲜活货物与易腐货物","MULTIPLE_CANDIDATES",["CN-LOG-01","CN-LOG-02"])
        self.check("如何设计铁路建筑限界","CLARIFY",context=True)

    def test_extended_cards_exact_literal_navigation(self):
        for c in self.cards[267:325]:
            for q in (c["zh_display"], c["en_original"]):
                if q:
                    self.check("铁路术语："+q,"LEXICAL_CANDIDATE",[c["card_id"]],True)

    def test_fixed_loader_and_new_source_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp); source=PAYLOAD
            for path in source.glob("KNOWLEDGE-CARDS*"):
                shutil.copyfile(path,target/path.name)
            for name in ("candidate_navigation.py","card_demo.py","ENGLISH-RESEARCH-EVIDENCE.json"):
                shutil.copyfile(source/name,target/name)
            command=[sys.executable,"-B",str(target/"candidate_navigation.py"),"--find","EU railway terminology: licence"]
            def rejected():
                run=subprocess.run(command,capture_output=True,text=True,timeout=30)
                self.assertEqual(run.returncode,2)
                result=json.loads(run.stdout)
                self.assertEqual(result["status"],"DATA_ERROR");self.assertEqual(result["items"],[])
            newest=target/"KNOWLEDGE-CARDS-15-CN-INFRA-BT-LOG.md"
            newest.unlink();rejected()
            shutil.copyfile(source/newest.name,newest)
            with newest.open("a",encoding="utf-8") as f:f.write("\nmodified\n")
            rejected()
            shutil.copyfile(source/newest.name,newest)
            with (target/"card_demo.py").open("a",encoding="utf-8") as f:f.write("\n# modified\n")
            rejected()

    def test_new_325_scope_count(self):
        self.assertEqual(len(self.cards),459)
        self.assertEqual(len({c["card_id"] for c in self.cards}),459)

    def test_actual_stdio_sdk(self):
        from mcp import ClientSession,StdioServerParameters
        from mcp.client.stdio import stdio_client
        async def run():
            params=StdioServerParameters(command=sys.executable,args=["-B",str(PAYLOAD / "candidate_navigation.py"),"--stdio"])
            async with stdio_client(params) as (rd,wr):
                async with ClientSession(rd,wr) as session:
                    await session.initialize()
                    listed=await session.list_tools()
                    self.assertEqual([t.name for t in listed.tools],["find_education_candidates"])
                    tool=listed.tools[0]
                    self.assertTrue(tool.annotations.readOnlyHint)
                    r=await session.call_tool("find_education_candidates",{"query":"课堂上听过应答器这个名称，我需要找它的学习资料。","rail_context":True})
                    self.assertFalse(r.isError)
                    data=r.structuredContent or json.loads(r.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["items"][0]["card_id"],BALISE)
                    bad=await session.call_tool("find_education_candidates",{"query":"如何检修应答器？","rail_context":True})
                    data=bad.structuredContent or json.loads(bad.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["items"],[])
                    eu=await session.call_tool("find_education_candidates",{"query":"EU railway terminology: journey"})
                    data=eu.structuredContent or json.loads(eu.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["items"][0]["card_id"],"EU-2021-782-3-11")
                    noeu=await session.call_tool("find_education_candidates",{"query":"journey","rail_context":True})
                    data=noeu.structuredContent or json.loads(noeu.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["items"],[])
                    for card in self.cards[135:155]:
                        for query in ("EU railway terminology: "+card["en_original"],"欧盟铁路术语："+card["zh_display"].removesuffix("（中文编辑拟称）")):
                            hit=await session.call_tool("find_education_candidates",{"query":query})
                            self.assertFalse(hit.isError)
                            data=hit.structuredContent or json.loads(hit.content[0].text)
                            if "result" in data:data=data["result"]
                            self.assertEqual(data["status"],"LEXICAL_CANDIDATE")
                            self.assertEqual(data["data_commit"],"4be6ce715d96a190aaabe848b3a306d6bd66e613")
                            self.assertEqual([i["card_id"] for i in data["items"]],[card["card_id"]])
                            self.assertNotIn("explanation",data["items"][0])
                        noeu=await session.call_tool("find_education_candidates",{"query":card["en_original"],"rail_context":True})
                        data=noeu.structuredContent or json.loads(noeu.content[0].text)
                        if "result" in data:data=data["result"]
                        self.assertFalse(any(i.get("source_region")=="EU" for i in data["items"]))
                    for card in self.cards[155:172]:
                        bare=card["zh_display"]
                        for suffix in ("（中文编辑拟称）","（中文教学限定）"):bare=bare.removesuffix(suffix)
                        for query in (card["en_original"],bare):
                            hit=await session.call_tool("find_education_candidates",{"query":query,"rail_context":True})
                            self.assertFalse(hit.isError)
                            data=hit.structuredContent or json.loads(hit.content[0].text)
                            if "result" in data:data=data["result"]
                            self.assertEqual(data["status"],"LEXICAL_CANDIDATE")
                            self.assertEqual(data["data_commit"],"4be6ce715d96a190aaabe848b3a306d6bd66e613")
                            self.assertEqual([i["card_id"] for i in data["items"]],[card["card_id"]])
                            self.assertEqual(data["items"][0]["source_region"],"CN")
                            self.assertNotIn("explanation",data["items"][0])
                    for card in self.cards[172:200]:
                        for query, context, status in (
                            (card["zh_display"],True,"LEXICAL_CANDIDATE"),
                            ("英国铁路术语："+card["zh_display"],False,"CLARIFY"),
                            ("欧盟铁路术语："+card["zh_display"],False,"CLARIFY")):
                            hit=await session.call_tool("find_education_candidates",{"query":query,"rail_context":context})
                            self.assertFalse(hit.isError)
                            data=hit.structuredContent or json.loads(hit.content[0].text)
                            if "result" in data:data=data["result"]
                            self.assertEqual(data["status"],status)
                            if status=="LEXICAL_CANDIDATE":
                                self.assertEqual([i["card_id"] for i in data["items"]],[card["card_id"]])
                                self.assertEqual(data["items"][0]["en_verification_status"],"UNVERIFIED_OFFICIAL_ENGLISH")
                            else:self.assertEqual(data["items"],[])
                    for card in self.cards[200:214]:
                        queries=[(card["zh_display"],True,"LEXICAL_CANDIDATE"),
                                 ("英国铁路术语："+card["zh_display"],False,"CLARIFY"),
                                 ("欧盟铁路术语："+card["zh_display"],False,"CLARIFY")]
                        if card["en_original"]:
                            queries.append((card["en_original"],True,"LEXICAL_CANDIDATE"))
                        for query,context,status in queries:
                            hit=await session.call_tool("find_education_candidates",{"query":query,"rail_context":context})
                            self.assertFalse(hit.isError)
                            data=hit.structuredContent or json.loads(hit.content[0].text)
                            if "result" in data:data=data["result"]
                            self.assertEqual(data["status"],status)
                            if status=="LEXICAL_CANDIDATE":
                                self.assertEqual([i["card_id"] for i in data["items"]],[card["card_id"]])
                                self.assertEqual(data["items"][0]["en_verification_status"],card["en_verification_status"])
                            else:self.assertEqual(data["items"],[])
                    for card in self.cards[214:267]:
                        bare=card["zh_display"].removesuffix("（中文教学限定）")
                        queries=[(bare,True,"LEXICAL_CANDIDATE"),
                                 ("英国铁路术语："+bare,False,"CLARIFY"),
                                 ("欧盟铁路术语："+bare,False,"CLARIFY")]
                        if card["en_original"]:
                            queries.append((card["en_original"],True,"LEXICAL_CANDIDATE"))
                        for query,context,status in queries:
                            hit=await session.call_tool("find_education_candidates",{"query":query,"rail_context":context})
                            self.assertFalse(hit.isError)
                            data=hit.structuredContent or json.loads(hit.content[0].text)
                            if "result" in data:data=data["result"]
                            self.assertEqual(data["status"],status)
                            if status=="LEXICAL_CANDIDATE":
                                self.assertEqual([i["card_id"] for i in data["items"]],[card["card_id"]])
                                self.assertEqual(data["items"][0]["en_verification_status"],card["en_verification_status"])
                            else:self.assertEqual(data["items"],[])
                    afc=await session.call_tool("find_education_candidates",{"query":"AFC","rail_context":True})
                    data=afc.structuredContent or json.loads(afc.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["items"][0]["en_source_abbreviation"],"AFC")
            original=StdioServerParameters(command=sys.executable,args=["-B",str(PAYLOAD / "card_demo.py"),"--stdio"])
            async with stdio_client(original) as (rd,wr):
                async with ClientSession(rd,wr) as session:
                    await session.initialize()
                    listed=await session.list_tools()
                    self.assertEqual([t.name for t in listed.tools],["lookup_education_card"])
                    r=await session.call_tool("lookup_education_card",{"query":"轨道电路"})
                    self.assertFalse(r.isError)
                    data=r.structuredContent or json.loads(r.content[0].text)
                    if "result" in data:data=data["result"]
                    self.assertEqual(data["status"],"EDUCATION_CARD")
        asyncio.run(asyncio.wait_for(run(),timeout=120))
if __name__=="__main__":unittest.main()
