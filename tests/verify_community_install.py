"""Installed-package real MCP regression for the independent community label supplement."""
import asyncio
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import railterms_education
from railterms_education.manifest import FILES,verify
from railterms_education.standards import _load_index

assert importlib.metadata.version("railterms-mcp-reference")=="0.1.16"
pkg=Path(railterms_education.__file__).resolve().parent
assert pkg.is_relative_to(Path(sys.prefix).resolve()),(pkg,sys.prefix)
payload=pkg/'payload';verify(payload)
assert len(FILES)==49
demo=runpy.run_path(str(payload/'card_demo.py'));cards=demo['load_cards']();byid={c['card_id']:c for c in cards}
assert len(cards)==497
idx=_load_index();assert (len(idx.by_id),sum(map(len,idx.records.values())),len(idx.records))==(497,342,234)
bindir=Path(sys.executable).parent

async def calls(entry,tool,queries):
    params=StdioServerParameters(command=str(bindir/entry),args=['--stdio'],cwd=os.getcwd(),env={'PYTHONDONTWRITEBYTECODE':'1'})
    async with stdio_client(params) as (r,w), ClientSession(r,w) as c:
        await c.initialize()
        works=(await c.list_tools()).tools
        assert [x.name for x in works]==[tool] and works[0].annotations.readOnlyHint
        assert not (await c.list_resources()).resources and not (await c.list_prompts()).prompts
        out=[]
        for q in queries:
            res=await c.call_tool(tool,q);assert not res.isError
            v=res.structuredContent or json.loads(res.content[0].text);out.append(v.get('result',v))
    return out

async def main():
    ep=[('guide dog','CN-PAX-25'),(' GUIDE DOG ','CN-PAX-25'),('Chunyun','CN-PAX-18'),('chunyun','CN-PAX-18'),('服务犬','CN-PUBSVC-02'),('CN-PUBSVC-02','CN-PUBSVC-02'),('导盲犬','CN-PAX-25'),('春运','CN-PAX-18')]
    en=['service dog','Service Dog','guide dogs','guide-dog','guide  dog','guide','guide dog please','railway guide dog','Chunyun travel','Spring Festival travel season','Q38782','Q39398','Q3275022','2590202147','https://www.wikidata.org/wiki/Special:EntityData/Q38782.json','https://www.wikidata.org/wiki/Wikidata:Licensing']
    nq=[('guide dog',True,'LEXICAL_CANDIDATE','CN-PAX-25'),('railway terminology: guide dog',False,'LEXICAL_CANDIDATE','CN-PAX-25'),('铁路术语：Chunyun',False,'LEXICAL_CANDIDATE','CN-PAX-18'),('Chunyun',True,'LEXICAL_CANDIDATE','CN-PAX-18'),('铁路术语：服务犬',False,'LEXICAL_CANDIDATE','CN-PUBSVC-02'),('guide dog',False,'CLARIFY',None),('Chunyun',False,'CLARIFY',None),('英国铁路术语：guide dog',True,'CLARIFY',None),('欧盟铁路术语：Chunyun',True,'CLARIFY',None),('clinical guide dog',True,'CLARIFY',None),('railway guide dog',True,'NOT_FOUND',None),('铁路术语：guide dog please',True,'NOT_FOUND',None),('service dog',True,'NOT_FOUND',None),('铁路术语：guide-dog',True,'NOT_FOUND',None),('铁路术语：guide dogs',True,'NOT_FOUND',None),('铁路术语：not guide dog',True,'CLARIFY',None),('铁路术语：Q38782',True,'NOT_FOUND',None)]
    eq=await calls('railterms-lookup','lookup_education_card',[{'query':q} for q,_ in ep]+[{'query':q} for q in en])
    for i,(q,cid) in enumerate(ep):
        item=eq[i];assert item['status']=='EDUCATION_CARD' and item['items']==[byid[cid]],(q,item)
        card=item['items'][0];row=card['independent_community_english']
        assert card['en_original']=='' and card['en_verification_status']==row['baseline_en_verification_status']
        assert card['source_license']==row['baseline_source_license'] and card['source_license']!='CC0-1.0'
        assert row['source_license']=='CC0-1.0' and '非铁路标准审定译名' in row['notice']
        if i<4:assert '非铁路标准审定译名' in item['notice']
        if cid=='CN-PUBSVC-02':assert not row['recommended_index']
    assert all(x['status']=='NOT_FOUND' and not x['items'] for x in eq[len(ep):])
    nv=await calls('railterms-candidates','find_education_candidates',[{'query':q,'rail_context':c} for q,c,_,_ in nq])
    for (q,c,stat,cid),r in zip(nq,nv):
        assert r['status']==stat and [x['card_id'] for x in r['items']]==([cid] if cid else []),(q,r)
        if cid:
            item=r['items'][0];row=item['independent_community_english'];assert row==byid[cid]['independent_community_english']
            assert all(item.get(k)==byid[cid].get(k) for k in ('en_original','en_verification_status','source_license','license_url','source_links','attribution_and_changes'))
            if cid!='CN-PUBSVC-02':
                assert item['matches'][0]['matched_field']=='independent_community_english'
                assert item['evidence_label']=='LITERAL_EXACT_QUERY' and '非铁路标准审定译名' in r['reason']
            else:assert not row['recommended_index'] and item['matches'][0]['matched_field']!='independent_community_english'
    # The new community aliases are not recognized by the standard metadata index.
    sq=['guide dog','Chunyun','service dog','CN-PAX-25','CN-PUBSVC-02','CN-PAX-18']
    sr=await calls('railterms-standards','lookup_standard_references',[{'query':q} for q in sq])
    for q,r in zip(sq,sr):assert r==idx.lookup(q),q
    assert all(not r['items'] for r in sr[:3])
    # Genuine CLI and installed payload tamper checks in disposable copies.
    probes=[('railterms-lookup',['--lookup','guide dog'],'CN-PAX-25'),
            ('railterms-candidates',['--find','铁路术语：Chunyun'],'CN-PAX-18'),
            ('railterms-standards',['--lookup','guide dog'],None)]
    for e,args,cid in probes:
        r=subprocess.run([str(bindir/e),*args],capture_output=True,text=True,check=True);j=json.loads(r.stdout)
        if cid:assert j['items'][0]['card_id']==cid
        else:assert not j['items']
    tamper=0
    for mode in ('changed','missing'):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);shutil.copytree(pkg,d/pkg.name)
            path=d/pkg.name/'payload'/demo['COMMUNITY_FILE']
            if mode=='changed':path.write_bytes(path.read_bytes()+b'\n')
            else:path.unlink()
            for entry,opts in [('cards',['--lookup','guide dog']),('candidates',['--find','铁路术语：Chunyun'])]:
                script=f'from railterms_education.cli import {entry}; {entry}()'
                r=subprocess.run([sys.executable,'-c',script,*opts],cwd=d,env={**os.environ,'PYTHONPATH':t},capture_output=True,text=True)
                assert r.returncode==2 and not r.stdout and ('checksum mismatch' in r.stderr or 'Missing' in r.stderr),(mode,entry,r.stderr)
                tamper+=1
    print(json.dumps({'community_evidence_nonofficial':True,'cards':497,'associations':342,'covered':234,'exact_sdk':len(eq),'candidate_sdk':len(nv),'standards_sdk':len(sr),'actual_sdk_calls':len(eq)+len(nv)+len(sr),'cli_checks':len(probes),'tamper_rejections':tamper,'sdk':importlib.metadata.version('mcp'),'data_sha256':hashlib.sha256((payload/demo['COMMUNITY_FILE']).read_bytes()).hexdigest()},ensure_ascii=False))
if __name__=='__main__':asyncio.run(main())
