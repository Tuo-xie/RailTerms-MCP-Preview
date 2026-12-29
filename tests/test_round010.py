import json,runpy,unittest
from pathlib import Path
from railterms_education import standards
from railterms_education.manifest import FILES,verify
class Round010(unittest.TestCase):
    def test_resources_and_guards(self):
        root=Path(standards.__file__).parent
        payload=root/'payload'
        verify(payload)
        cards=runpy.run_path(str(payload/'card_demo.py'))['load_cards']()
        idx={c['card_id']:c for c in cards}
        self.assertEqual(len(cards),480)
        for name in ['KNOWLEDGE-CARDS-22-EXTENDED.json','SOURCE-NOTES-22.json']:
            self.assertIn(name,FILES)
        guards=json.loads((payload/'SOURCE-NOTES-22.json').read_bytes())
        self.assertEqual(len(guards),11)
        later_guards={(g['card_id'],g['field']):g for g in json.loads((payload/'SOURCE-NOTES-25.json').read_bytes())}
        for g in guards:
            self.assertEqual(g['field'],'attribution_and_changes')
            key=(g['card_id'],g['field'])
            if key in later_guards:
                self.assertEqual(later_guards[key]['expected'],g['replacement'])
                self.assertEqual(idx[g['card_id']][g['field']],later_guards[key]['replacement'])
            else:
                self.assertEqual(idx[g['card_id']][g['field']],g['replacement'])
        self.assertEqual(cards[416:427],json.loads((payload/'KNOWLEDGE-CARDS-22-EXTENDED.json').read_bytes()))
    def test_history_scope_and_future(self):
        index=standards._load_index()
        result=index.lookup('CN-STAT5-02')
        self.assertEqual(len(result['items']),3)
        self.assertTrue(all(x['status_as_of']=='UNKNOWN' for x in result['items']))
        self.assertEqual(sum(len(index.lookup(k,'2031-01-01')['items']) for k in index.records),302)
        self.assertTrue(all(x['status_as_of']=='UNKNOWN' for k in index.records for x in index.lookup(k,'2031-01-01')['items']))
