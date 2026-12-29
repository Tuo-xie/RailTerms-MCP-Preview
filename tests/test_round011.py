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
        self.assertEqual(digest(prior),"8322c901a93897a62a273cd84f9acee1a9c66dd45a0dceaeee7e8bc56bc75f95")
        self.assertEqual(digest(self.rows[:209]),"19447ecf4f3103a5c0505479b764f98c87be440b502c1dacb121d916c165aec6")
        self.assertEqual(self.cards[427:438],json.loads((self.payload/'KNOWLEDGE-CARDS-23-EXTENDED.json').read_bytes()))
        self.assertEqual((len(self.cards),len(self.rows),len(self.index.records)),(459,263,162))
        verify(self.payload)
        self.assertIn('KNOWLEDGE-CARDS-23-EXTENDED.json',FILES)
        self.assertEqual(len(FILES),36)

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
            self.assertEqual(actual['rights_basis'],'OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE')
        self.assertEqual(self.index.lookup('CN-INDHER-01')['status'],'NO_REFERENCES')
