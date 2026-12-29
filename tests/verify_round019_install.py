"""Run from outside the source tree using an installed distribution."""
import asyncio,json,sys,runpy
from pathlib import Path
import railterms_education
from verify_round018_install import call

async def main():
    root=Path(railterms_education.__file__).resolve().parent
    assert root.is_relative_to(Path(sys.prefix).resolve())
    data=root/'payload'
    cards=runpy.run_path(str(data/'card_demo.py'))['load_cards']()
    by_id={x['card_id']:x for x in cards}
    assert by_id['CN-GPUB-03']['zh_display']=='铁路残疾人旅客专用票额'
    assert by_id['CN-GPUB-07']['zh_display']=='爱心预约'
    notes=json.loads((data/'SOURCE-NOTES-21.json').read_bytes())
    ids=[x['card_id'] for x in cards[411:416]]+list(notes)
    assert len(ids)==9
    exact=await call('railterms-lookup','lookup_education_card',[{'query':k} for k in ids+['Railway Operating Mileage']])
    nav=await call('railterms-candidates','find_education_candidates',[{'query':by_id[k]['zh_display'],'rail_context':True} for k in ids])
    for k,e,n in zip(ids,exact,nav):
        assert e['items']==[by_id[k]]
        assert [x['card_id'] for x in n['items']]==[k]
        for field,value in notes.get(k,{}).items():
            assert e['items'][0][field]==n['items'][0][field]==value
    assert exact[-1]['items']==[by_id['CN-STAT-02']]
    rows=json.loads((root/'standard_references.json').read_bytes())
    keys=['CN-STAT-01','CN-VEH-06','CN-INFO-04','CN-FG2-01','CN-GREEN-04','CN-LOG-03','CN-HER-10','CN-PUB-05']
    qs=[dict(query=k,as_of=day) for k in keys for day in ('2026-12-28','2031-01-01')]
    answers=await call('railterms-standards','lookup_standard_references',qs)
    for q,a in zip(qs,answers):
        expected={x['reference_code']:x for x in rows if x['term_id']==q['query']}
        assert len(a['items'])==len(expected)>0
        for y in a['items']:
            x=expected[y['reference_code']]
            assert all(y[k]==v for k,v in x.items())
            assert y['status_as_of']==(x['status_at_check'] if q['as_of']==x['checked_at'] else 'UNKNOWN')
    loss=await call('railterms-lookup','lookup_education_card',[{'query':'CN-SVC3-03'},{'query':'行李运输损失凭证'}])
    card=by_id['CN-SVC3-03']
    assert all(x['items']==[card] for x in loss)
    assert card['explanation']=='针对铁路行李运输中行李受损、遗失或运输延误情形的一类记录性凭证。'
    original=next(x for x in json.loads((data/'KNOWLEDGE-CARDS-19-EXTENDED.json').read_bytes()) if x['card_id']=='CN-SVC3-03')
    assert all(card[k]==v for k,v in original.items() if k!='explanation')
    print('round019',len(exact)+len(nav)+len(answers)+len(loss),'SDK calls passed')
if __name__=='__main__':
    asyncio.run(main())
