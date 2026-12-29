"""Release-specific resource, source and provenance checks."""
import json
import unittest
from pathlib import Path
from railterms_education import standards as st
from railterms_education.manifest import FILES

class Round019(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx=st._load_index()
        cls.data=Path(st.__file__).parent/'payload'

    def test_resources(self):
        self.assertEqual(len(FILES),36)
        for name in ('KNOWLEDGE-CARDS-21-EXTENDED.json','SOURCE-NOTES-21.json'):
            self.assertIn(name,FILES)
        self.assertEqual(len(json.loads((self.data/'ENGLISH-RESEARCH-EVIDENCE.json').read_bytes())),10)

    def test_associations(self):
        rows=json.loads((self.data.parent/'standard_references.json').read_bytes())
        self.assertEqual(len({(x['term_id'],x['reference_code']) for x in rows[:195]}),195)
        self.assertEqual(len({x["term_id"] for x in rows[:195]}),102)
        self.assertEqual(sum(x['kind']=='policy' and x['status_at_check']=='UNKNOWN' for x in rows[185:195]),6)
        for x in rows[177:195]:
            self.assertTrue(all(y['status_as_of']=='UNKNOWN' for y in self.idx.lookup(x['term_id'],'2031-01-01')['items']))

    def test_reviewed_links(self):
        for url in st.REVIEWED_PAGES:
            st._urls([url])
            with self.assertRaises(ValueError):
                st._urls([url+'?unreviewed'])

    def test_provenance(self):
        notes=json.loads((self.data/'SOURCE-NOTES-21.json').read_bytes())
        self.assertEqual(set(notes),{'CN-GREEN-08','CN-PAX-21','CN-PAX-22','CN-STAT-02'})
        for fields in notes.values():
            self.assertLessEqual(set(fields),{'source_links','source_locator','source_context_links','source_context_notice','attribution_and_changes'})
        self.assertIn('单位表述与中文不符',notes['CN-STAT-02']['attribution_and_changes'])


    def test_baggage_loss_certificate_scope(self):
        import runpy
        cards=runpy.run_path(str(self.data/'card_demo.py'))['load_cards']()
        card=next(x for x in cards if x['card_id']=='CN-SVC3-03')
        original=next(x for x in json.loads((self.data/'KNOWLEDGE-CARDS-19-EXTENDED.json').read_bytes()) if x['card_id']=='CN-SVC3-03')
        self.assertEqual(original['explanation'],'针对行李运输中出现损失或相关异常情况而形成的一类记录性凭证。')
        self.assertEqual(card['explanation'],'针对铁路行李运输中行李受损、遗失或运输延误情形的一类记录性凭证。')
        for key in original:
            if key!='explanation':
                self.assertEqual(card[key],original[key],key)
