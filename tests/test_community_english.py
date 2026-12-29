"""Independent CC0 word forms only; not official or cross-jurisdiction translations."""
import copy
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest

PAYLOAD=Path(__file__).resolve().parents[1]/"railterms_education"/"payload"
sys.path.insert(0,str(PAYLOAD))
import card_demo
from candidate_navigation import Navigator
from railterms_education.manifest import FILES,verify
from railterms_education.standards import _load_index

class CommunityEnglishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards=card_demo.load_cards();cls.byid={c['card_id']:c for c in cls.cards};cls.nav=Navigator(cls.cards)
        cls.rows=json.loads((PAYLOAD/card_demo.COMMUNITY_FILE).read_bytes())

    def test_fixed_resource_and_baseline_provenance(self):
        self.assertEqual(FILES[card_demo.COMMUNITY_FILE],card_demo.COMMUNITY_SHA)
        verify(PAYLOAD)
        self.assertEqual(len(self.cards),497)
        self.assertEqual({c['card_id'] for c in self.cards if 'independent_community_english' in c},{'CN-PAX-25','CN-PUBSVC-02','CN-PAX-18'})
        for row in self.rows:
            c=self.byid[row['card_id']]
            self.assertEqual(c['independent_community_english'],row)
            self.assertEqual(c['en_original'],row['baseline_en_original'])
            self.assertEqual(c['en_original'],"")
            self.assertEqual(c['en_verification_status'],row['baseline_en_verification_status'])
            self.assertEqual(c['source_license'],row['baseline_source_license'])
            self.assertNotEqual(c['source_license'],row['source_license'])
            self.assertEqual(row['source_license'],"CC0-1.0")
            self.assertEqual(row['source_url'],"https://www.wikidata.org/wiki/Special:EntityData/"+row['entity']+".json")
            self.assertIn("非铁路标准审定译名",row['notice'])
            self.assertNotIn('independent_research_english',c)
            self.assertTrue(all(x['url']!=row['source_url'] for x in c['source_links']))
            self.assertEqual(card_demo.lookup_cards(self.cards,c['zh_display'])['items'],[c])
        self.assertEqual(sum('independent_research_english' in c for c in self.cards),10)
        self.assertEqual(sum(c.get('independent_research_english',{}).get('recommended_index',False) for c in self.cards),8)
        self.assertEqual(sum(r['recommended_index'] for r in self.rows),2)
        idx=_load_index()
        self.assertEqual((len(idx.by_id),sum(map(len,idx.records.values())),len(idx.records)),(497,342,234))

    def test_complete_exact_only(self):
        for q,cid in [('guide dog','CN-PAX-25'),(' GUIDE DOG ','CN-PAX-25'),('Chunyun','CN-PAX-18'),('chunyun','CN-PAX-18')]:
            result=card_demo.lookup_cards(self.cards,q)
            self.assertEqual(result['status'],'EDUCATION_CARD')
            self.assertEqual(result['items'],[self.byid[cid]])
            self.assertIn('非铁路标准审定译名',result['notice'])
        for q in ['service dog','Service Dog','guide dogs','guide-dog','guide  dog','guide','dog','xguide dog','guide dog please','railway guide dog','Chunyun travel','Spring Festival travel season','Q38782','Q39398','Q3275022','2590202147','https://www.wikidata.org/wiki/Special:EntityData/Q38782.json','https://www.wikidata.org/wiki/Wikidata:Licensing']:
            r=card_demo.lookup_cards(self.cards,q)
            self.assertEqual((r['status'],r['items']),('NOT_FOUND',[]),q)

    def test_navigation_complete_context_and_display_only(self):
        for q,scope,cid in [('guide dog',True,'CN-PAX-25'),('railway terminology: guide dog',False,'CN-PAX-25'),('铁路术语：Chunyun',False,'CN-PAX-18'),('Chunyun',True,'CN-PAX-18')]:
            r=self.nav.search(q,scope)
            self.assertEqual(r['status'],'LEXICAL_CANDIDATE')
            self.assertEqual([x['card_id'] for x in r['items']],[cid])
            item=r['items'][0]
            self.assertEqual(item['independent_community_english'],self.byid[cid]['independent_community_english'])
            self.assertEqual(item['matches'][0]['matched_field'],'independent_community_english')
            self.assertEqual(item['evidence_label'],'LITERAL_EXACT_QUERY')
            self.assertIn('非铁路标准审定译名',r['reason'])
        r=self.nav.search('铁路术语：服务犬',False)
        self.assertEqual([x['card_id'] for x in r['items']],['CN-PUBSVC-02'])
        self.assertFalse(r['items'][0]['independent_community_english']['recommended_index'])
        self.assertNotEqual(r['items'][0]['matches'][0]['matched_field'],'independent_community_english')
        cases=[('guide dog',False,'CLARIFY'),('Chunyun',False,'CLARIFY'),
               ('英国铁路术语：guide dog',True,'CLARIFY'),('欧盟铁路术语：Chunyun',True,'CLARIFY'),
               ('clinical guide dog',True,'CLARIFY'),('railway guide dog',True,'NOT_FOUND'),
               ('铁路术语：guide dog please',True,'NOT_FOUND'),('service dog',True,'NOT_FOUND'),
               ('铁路术语：guide-dog',True,'NOT_FOUND'),('铁路术语：guide dogs',True,'NOT_FOUND'),
               ('铁路术语：not guide dog',True,'CLARIFY'),('铁路术语：Q38782',True,'NOT_FOUND')]
        for q,context,status in cases:
            r=self.nav.search(q,context)
            self.assertEqual((r['status'],r['items']),(status,[]),(q,r))
        # Long sentence may still find unrelated historical terms, but not the new labels.
        for q in ['铁路课程中讲到 guide dog 和站台，请找出处。','铁路术语：Chunyun and railway station']:
            r=self.nav.search(q,True)
            self.assertFalse(any(m['matched_field']=='independent_community_english' for x in r['items'] for m in x['matches']),r)

    def test_conflict_and_tamper_guards(self):
        base=[dict(c) for c in self.cards]
        for c in base:c.pop('independent_community_english',None)
        # Exercise conflict checks independently of the fixed data checksum.
        example=copy.deepcopy(base);example[0]['en_original']='GUIDE   DOG'
        with self.assertRaisesRegex(ValueError,'冲突'):card_demo._community_evidence(example)
        example=copy.deepcopy(base);example[0]['source_doi']='Chunyun'
        with self.assertRaisesRegex(ValueError,'冲突'):card_demo._community_evidence(example)
        example=copy.deepcopy(base);example[0]['independent_research_english']={'independent_research_en':'GUIDE DOG'}
        with self.assertRaisesRegex(ValueError,'冲突'):card_demo._community_evidence(example)
        example=copy.deepcopy(base);next(c for c in example if c['card_id']=='CN-PAX-25')['en_verification_status']='SOURCE_COMMUNITY_WORD_FORM'
        with self.assertRaisesRegex(ValueError,'原卡不一致'):card_demo._community_evidence(example)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'payload';shutil.copytree(PAYLOAD,p)
            target=p/card_demo.COMMUNITY_FILE;target.write_bytes(target.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'checksum mismatch'):verify(p)
            with self.assertRaisesRegex(ValueError,'社区英文补证校验失败'):runpy.run_path(str(p/'card_demo.py'))['load_cards']()
            target.unlink()
            with self.assertRaisesRegex(ValueError,'Missing'):verify(p)
            with self.assertRaisesRegex(ValueError,'社区英文补证资源缺失'):runpy.run_path(str(p/'card_demo.py'))['load_cards']()
if __name__=='__main__':unittest.main()
