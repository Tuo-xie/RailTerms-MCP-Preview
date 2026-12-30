import hashlib,json,runpy,unittest
from pathlib import Path
from railterms_education import standards
from railterms_education.manifest import FILES,verify

class Round011(unittest.TestCase):
    def setUp(self):
        self.payload=Path(standards.__file__).parent/'payload'
        self.demo=runpy.run_path(str(self.payload/'card_demo.py'))
        self.cards=self.demo['load_cards']()
        self.rows=json.loads((self.payload.parent/'standard_references.json').read_bytes())
        self.index=standards._load_index()

    def test_prior_objects_and_new_resources(self):
        digest=lambda value:hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        # P audit: only ORR source_locator presentation may differ.
        # Reverse the exact approved format, retaining the original historical digest.
        import re
        prior=[dict(c) for c in self.cards[:427]]
        # Verify the two article credits before reconstructing the historical digest.
        by_id = {c["card_id"]: c for c in prior}
        for key, credit in (
            ("CN-HER-01", "© 2019 by the authors. Licensee MDPI, Basel, Switzerland. "),
            ("CN-HER-02", "© 2025 by author(s) and Hans Publishers Inc. "),
        ):
            current = by_id[key]["attribution_and_changes"]
            self.assertEqual(current.count(credit), 1)
            by_id[key]["attribution_and_changes"] = current.replace(credit, "原刊作者及出版方署名，")
        orr=[c for c in prior if c["card_id"].startswith("GB-ORR-")]
        self.assertEqual(len(orr),16)
        for c in orr:
            match=re.fullmatch(r"([A-Z]) 栏 / (.+?)（原快照 L(\d+–\d+)）； https://www\.orr\.gov\.uk/glossary ；(.*)",c["source_locator"])
            self.assertIsNotNone(match)
            letter,headword,span,tail=match.groups()
            self.assertEqual(headword,c["en_original"])
            c["source_locator"]=f"{letter}, L{span}；https://www.orr.gov.uk/glossary；{tail}"
        for guard in json.loads((self.payload/'SOURCE-NOTES-25.json').read_bytes()):
            item=next(c for c in prior if c["card_id"]==guard["card_id"])
            self.assertEqual(item[guard["field"]],guard["replacement"])
            item[guard["field"]]=guard["expected"]
        # AY independently reviewed, exact appended cross-card distinctions.
        # Undo only the expected suffixes before comparing the historical digest.
        additions = {
            "10.12677/ojtt.2023.122014#term-service-quality": " 此处“服务质量”仅指该地铁研究的客运语境，不应当作铁路旅客运输服务质量的通用定义。",
            "CN-PAX-14": " 与“电子发票（铁路电子客票）”的财务凭证语境不同；同一词形在不同来源中不自动等同。",
            "10.3390/su18126037#term-average-transport-distance": " 与中国正式统计制度词形“旅客平均行程”概念相近，不认定不同来源的统计口径相同。",
            "CN-CORE-14": " 与正式统计词形“旅客发送量”和“始发旅客人数”有关，但不能仅凭名称认定统计口径一致。",
        }
        for cid, extra in additions.items():
            item = next(c for c in prior if c["card_id"] == cid)
            self.assertTrue(item["distinction"].endswith(extra), cid)
            item["distinction"] = item["distinction"].removesuffix(extra)
        community_raw = (self.payload/'ENGLISH-COMMUNITY-EVIDENCE.json').read_bytes()
        self.assertEqual(hashlib.sha256(community_raw).hexdigest(),"49ecbb9986ab33cd757527fde9c6ebf1104e94bb84cabd47927c8e7a1f585d2c")
        supplements = {r["card_id"]:r for r in json.loads(community_raw)}
        self.assertEqual(set(supplements),{"CN-PAX-25","CN-PUBSVC-02","CN-PAX-18"})
        self.assertEqual({c["card_id"] for c in prior if "independent_community_english" in c},{"CN-PAX-25","CN-PAX-18"})
        for item in prior:
            if item["card_id"] in {"CN-PAX-25","CN-PAX-18"}:
                self.assertEqual(item["independent_community_english"], supplements[item["card_id"]])
                del item["independent_community_english"]
        self.assertEqual(digest(prior),"8322c901a93897a62a273cd84f9acee1a9c66dd45a0dceaeee7e8bc56bc75f95")
        self.assertEqual(digest(self.rows[:209]),"19447ecf4f3103a5c0505479b764f98c87be440b502c1dacb121d916c165aec6")
        later = [dict(c) for c in self.cards[427:438]]
        self.assertEqual({c["card_id"] for c in later if "independent_community_english" in c},{"CN-PUBSVC-02"})
        item = next(c for c in later if c["card_id"] == "CN-PUBSVC-02")
        self.assertEqual(item["independent_community_english"], supplements[item["card_id"]])
        del item["independent_community_english"]
        item = next(c for c in later if c["card_id"] == "CN-PAXMETRIC-01")
        extra = " 与跨来源研究卡“铁路旅客平均运距”概念相近，但不认定两者的统计口径相同。"
        self.assertTrue(item["distinction"].endswith(extra))
        item["distinction"] = item["distinction"].removesuffix(extra)
        self.assertEqual(later,json.loads((self.payload/'KNOWLEDGE-CARDS-23-EXTENDED.json').read_bytes()))
        self.assertEqual((len(self.cards),len(self.rows),len(self.index.records)),(497,343,235))
        verify(self.payload)
        self.assertIn('KNOWLEDGE-CARDS-23-EXTENDED.json',FILES)
        self.assertEqual(len(FILES),50)

    def test_exact_new_and_related_old_not_conflated(self):
        for c in self.cards[427:]:
            for q in (c['card_id'],c['zh_display'],c['en_original']):
                if q:self.assertEqual(self.demo['lookup_cards'](self.cards,q)['items'],[c])
        self.assertEqual(self.demo['lookup_cards'](self.cards,'person with reduced mobility')['items'][0]['card_id'],'EU-2021-782-3-21')
        self.assertEqual(self.demo['lookup_cards'](self.cards,'导盲犬')['items'][0]['card_id'],'CN-PAX-25')

    def test_new_reference_boundaries(self):
        for row in self.rows[209:]:
            result=self.index.lookup(row['term_id'],'2031-01-01')
            actual=next(x for x in result['items'] if x['reference_code']==row['reference_code'])
            self.assertEqual(actual['status_as_of'],'UNKNOWN')
            self.assertTrue(actual['stale'])
            if (row['term_id'],row['reference_code']) == ('CN-STAT-INTERMODAL-01','交通运输部2023年统计公报'):
                self.assertEqual(actual['rights_basis'],'PUBLIC_METADATA_REFERENCE_ONLY')
                self.assertEqual(actual['kind'],'statistical')
                self.assertEqual(actual['relation'],'EXACT_WORD_FORM')
                self.assertEqual(actual['source_urls'],['https://xxgk.mot.gov.cn/jigou/zhghs/202406/t20240614_4142419.html'])
            else:
                self.assertEqual(actual['rights_basis'],'OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE')
        self.assertEqual([(r['term_id'],r['reference_code']) for r in self.rows[209:] if r['rights_basis']=='PUBLIC_METADATA_REFERENCE_ONLY'],[('CN-STAT-INTERMODAL-01','交通运输部2023年统计公报')])
        self.assertEqual(self.index.lookup('CN-INDHER-01')['status'],'NO_REFERENCES')
