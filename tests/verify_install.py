"""Verify installed reference package through real SDK and fixed payload, from a non-source directory."""
import asyncio
import hashlib
import importlib.metadata as md
import importlib.util
import json
from pathlib import Path
import sys
import runpy
import os
import shutil
import tempfile
import subprocess
from collections import Counter
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import railterms_education
from railterms_education.manifest import verify,FILES,SOURCE_COMMIT,DATA_COMMIT

pkg = Path(railterms_education.__file__).resolve().parent
assert pkg.is_relative_to(Path(sys.prefix).resolve())
assert md.version("railterms-mcp-reference") == "0.1.17"
assert importlib.util.find_spec("railterms") is None, "old framework must not be installed or required"
assert len(FILES)==50
verify(pkg/"payload")
cards=runpy.run_path(str(pkg/"payload"/"card_demo.py"))["load_cards"]()
assert len(cards)==len({c["card_id"] for c in cards})==497
assert Counter(c["en_verification_status"] for c in cards[243:267]) == {"UNVERIFIED_OFFICIAL_ENGLISH":11,"SOURCE_RESEARCH_WORD_FORM":13}

def decode(res):
    assert not res.isError
    data=res.structuredContent or json.loads(res.content[0].text)
    return data.get("result",data)

bindir=Path(sys.executable).parent

async def run(command,tool,queries):
    params=StdioServerParameters(command=str(bindir/command),args=["--stdio"],cwd=os.getcwd(),env={"PYTHONDONTWRITEBYTECODE":"1"})
    async with stdio_client(params) as (r,w), ClientSession(r,w) as client:
        init=await client.initialize()
        listed=(await client.list_tools()).tools
        assert [t.name for t in listed]==[tool]
        assert listed[0].annotations.readOnlyHint
        assert not (await client.list_resources()).resources
        assert not (await client.list_prompts()).prompts
        answers=[]
        for query in queries:
            answers.append(decode(await client.call_tool(tool,query)))
        print(f"{command}: {len(answers)} real SDK calls, protocol {init.protocolVersion}",flush=True)
        return answers

async def main():
    exact_q=[{"query":c["card_id"]} for c in cards]
    checks=[(c,z) for c in cards for z in [c["zh_display"],c["en_original"]] if z]
    all_forms=[(c,z) for c in cards for z in [c["zh_display"],c["en_original"]] if z]
    exact_q += [{"query":z} for c,z in all_forms]
    supplement=[(c,c["independent_research_english"]) for c in cards if "independent_research_english" in c]
    assert len(supplement)==10
    for c,e in supplement:
        assert c["en_original"]=="" and e["baseline_en_original"]==""
        assert e["source"]["source_license"]=="CC-BY-4.0" and e["source"]["license_url"]=="https://creativecommons.org/licenses/by/4.0/"
        assert e["source"]["doi"] and e["source"]["rights_holder"] and e["source"]["word_form_locator"] and e["source"]["license_locator"]
    supplemental_index=[(c,e["independent_research_en"]) for c,e in supplement if e["recommended_index"]]
    assert len(supplemental_index)==8
    exact_q += [{"query":z} for c,z in supplemental_index]
    negatives=["","—","Fastener System","Arrival-Departure Tracks","main beam","vault","UNVERIFIED_OFFICIAL_ENGLISH","UNVERIFIED_RESEARCH_ENGLISH","main line","freight turnover","Railway Locomotive","Rail-Water Intermodal Transport"]
    exact_q += [{"query":q} for q in negatives]
    exact=await run("railterms-lookup","lookup_education_card",exact_q)
    for c,result in zip(cards,exact):
        assert result["status"]=="EDUCATION_CARD" and result["items"]==[c],c["card_id"]
    for (c,_),result in zip(all_forms,exact[len(cards):]):
        assert result["status"]=="EDUCATION_CARD" and result["items"]==[c],c["card_id"]
    for (c,z),result in zip(supplemental_index,exact[len(cards)+len(all_forms):]):
        assert result["items"]==[c] and result["items"][0]["en_original"]=="" and result["items"][0]["independent_research_english"]["recommended_index"]
    for result in exact[-len(negatives):]:
        assert result["status"]=="NOT_FOUND" and not result["items"]
    nav_q=[{"query":("欧盟铁路术语：" if c["card_id"].startswith("EU-") else "铁路术语：")+z,"rail_context":True} for c,z in checks]
    checks+=supplemental_index
    nav_q += [{"query":"铁路术语："+z,"rail_context":True} for _,z in supplemental_index]
    nav_q += [{"query":"铁路术语：轨道扣件系统","rail_context":True},{"query":"欧盟铁路术语：journey"},{"query":"铁路术语：铁水联运"},{"query":"医学拱顶","rail_context":True},{"query":"如何设计铁路建筑限界","rail_context":True}]
    nav=await run("railterms-candidates","find_education_candidates",nav_q)
    for (c,_),result in zip(checks,nav):
        assert result["status"]=="LEXICAL_CANDIDATE" and [x["card_id"] for x in result["items"]]==[c["card_id"]],(c["card_id"],result)
        item=result["items"][0]
        assert all(item.get(k)==c.get(k) for k in ("source_links","en_verification_status","source_license","license_url","attribution_and_changes"))
        assert "explanation" not in item
    for (c,z),result in zip(supplemental_index,nav[len(checks)-8:]):
        assert result["items"][0]["matches"][0]["matched_field"]=="independent_research_english"
        assert result["items"][0]["independent_research_english"]==c["independent_research_english"]
    assert nav[-4]["items"][0]["card_id"]=="EU-2021-782-3-11"
    assert nav[-3]["items"][0]["card_id"]=="CN-LOG-05"
    assert not nav[-2]["items"] and not nav[-1]["items"]
    for alias,args,marker in [("railterms-education-cards",["--lookup","CN-VEH-01"],"CN-VEH-01"),("railterms-education-candidates",["--find","铁路术语：电力机车"],"CN-VEH-01")]:
        r=subprocess.run([str(bindir/alias),*args],capture_output=True,text=True,check=True)
        assert json.loads(r.stdout)["items"][0]["card_id"]==marker
    for entry,resource,opts in (("cards","KNOWLEDGE-CARDS-23-EXTENDED.json",["--lookup","铁路文化"]),("cards","KNOWLEDGE-CARDS-21-EXTENDED.json",["--lookup","爱心预约"]),("candidates","SOURCE-NOTES-21.json",["--find","团体票"]),("cards","KNOWLEDGE-CARDS-15-CN-INFRA-BT-LOG.md",["--lookup","电力机车"]),("candidates","candidate_navigation.py",["--find","铁路术语：电力机车"]),("cards","KNOWLEDGE-CARDS-16-EXTENDED.json",["--lookup","轨枕"]),("candidates","KNOWLEDGE-CARDS-16-EXTENDED.json",["--find","铁路术语：轨枕"]),("cards","ENGLISH-RESEARCH-EVIDENCE.json",["--lookup","无砟轨道"]),("candidates","KNOWLEDGE-CARDS-17-EXTENDED.json",["--find","铁路术语：轨枕"]),("cards","KNOWLEDGE-CARDS-18-EXTENDED.json",["--lookup","站线"]),("cards","KNOWLEDGE-CARDS-19-EXTENDED.json",["--lookup","站线"]),("cards","KNOWLEDGE-CARDS-20-EXTENDED.json",["--lookup","站线"])):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);shutil.copytree(pkg,d/pkg.name);p=d/pkg.name/"payload"/resource
            p.write_bytes(p.read_bytes()+b"\nmodified\n")
            script=f"from railterms_education.cli import {entry}; {entry}()"
            r=subprocess.run([sys.executable,"-c",script,*opts],cwd=d,env={**os.environ,"PYTHONPATH":t},capture_output=True,text=True)
            assert r.returncode==2 and "checksum mismatch" in r.stderr and not r.stdout
    files=md.files("railterms-mcp-reference")
    rights={x.name for x in files if "licenses" in x.parts}
    assert {"LICENSE","NOTICE","NOTICE.upstream","RIGHTS.md","ATTRIBUTION.md"}<=rights
    print(json.dumps({"unique_cards":len(cards),"old_card_count":480,"new_card_count":17,"exact_calls":len(exact),"candidate_calls":len(nav),"compatibility_aliases":2,"tamper_rejections":12,"rights_files":sorted(rights),"payload_resources":len(FILES),"SDK":md.version("mcp"),"python":sys.version.split()[0],"source_commit":SOURCE_COMMIT,"data_commit":DATA_COMMIT},ensure_ascii=False))
if __name__=="__main__": asyncio.run(main())
