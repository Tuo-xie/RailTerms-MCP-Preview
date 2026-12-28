#!/usr/bin/env python3
"""Public fixture installation acceptance for fixed 224-card companion; not a model benchmark."""
import argparse
import asyncio
import datetime
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

# The public source location contains the staging package of the same name.
# Remove only this script's directory from import search before importing the
# installed package; the explicit venv location assertion below still fails closed.
_script_dir = Path(__file__).resolve().parent
sys.path[:] = [entry for entry in sys.path
               if Path(entry or ".").resolve() != _script_dir]

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import railterms
import railterms_education
from railterms_education.manifest import FILES, verify, SOURCE_COMMIT, DATA_COMMIT

EXPECTED = [
 ("轨枕", "sleepers"), ("路基不均匀沉降", "Uneven Subgrade Settlement"),
 ("轨道平顺性", "Track Regularity"), ("无砟轨道", ""), ("有砟轨道", ""),
 ("道床", ""), ("初期支护", "Initial Support"), ("二次衬砌", "secondary lining"),
 ("浅埋隧道", "Shallow Buried Tunnel"), ("铁路桥梁支座", "Railway Bridge Bearing"),
 ("轨道车辆", "Rail Vehicle"), ("车轴", "Axle"), ("内燃机车", "Diesel Locomotive"),
 ("铁路客运量", "")
]
INFO = [
 ("城市轨道交通通信系统", "Communication System"), ("城市轨道交通传输系统（中文教学限定）", "Transmission System"), ("乘客信息系统", ""), ("铁路车站广播系统（中文教学限定）", "Broadcast System"), ("站厅", ""), ("城市轨道交通线网示意图", ""), ("无障碍通道", ""), ("助残设备", ""), ("服务备品", ""), ("运营服务质量承诺", "")
]
COMMON = ("card_id","zh_display","en_original","en_verification_status","source_links",
          "source_locator","source_license","license_url","scope","zh_name_basis",
          "attribution_and_changes","source_region","source_publication_doi")
def decode(res):
    if res.isError:
        raise ValueError("MCP isError")
    data=res.structuredContent
    if not isinstance(data,dict):
        data=json.loads(res.content[0].text)
    if "status" not in data and isinstance(data.get("result"),dict):
        data=data["result"]
    assert isinstance(data,dict)
    return data

def verify_new(item,cid,zh,en):
    official=cid.startswith("CN-INFO-") and int(cid[-2:])>=5
    status="UNVERIFIED_OFFICIAL_ENGLISH" if official else ("SOURCE_RESEARCH_WORD_FORM" if en else "UNVERIFIED_RESEARCH_ENGLISH")
    assert item["card_id"]==cid and item["zh_display"]==zh and item["en_original"]==en
    assert item["en_verification_status"]==status and item["source_region"]=="CN"
    if official:
        assert "Article 5(1)" in item["source_license"], item["source_license"]
    else:
        assert item["source_license"]=="CC-BY-4.0"
    assert all(item[k] for k in ("source_links","source_locator","license_url",
                                "attribution_and_changes","scope","zh_name_basis"))
    if not official:
        assert item["source_publication_doi"]
def same_fields(a,b):
    fields=set(a)&set(b)
    assert all(a[k]==b[k] for k in fields), sorted(k for k in fields if a[k]!=b[k])
    return len(fields)

async def service(work,label,command,args,queries):
    params=StdioServerParameters(command=str(command),args=args,cwd=str(work),env={"PYTHONDONTWRITEBYTECODE":"1"})
    rs=[]
    with (work/(label+".stderr")).open("x",encoding="utf-8") as err:
        async with stdio_client(params,errlog=err) as (r,w):
            async with ClientSession(r,w) as sess:
                init=await sess.initialize()
                names=[t.name for t in (await sess.list_tools()).tools]
                for name,payload in queries:
                    data=decode(await sess.call_tool(name,payload,read_timeout_seconds=datetime.timedelta(seconds=20)))
                    rs.append(data)
                print(label,"real calls",len(rs),"protocol",init.protocolVersion,"tools",names,flush=True)
    return names,rs,{"protocol":init.protocolVersion,"tools":names,"calls":len(rs)}

async def execute(work,venv,pkg):
    bindir=venv/("Scripts" if os.name=="nt" else "bin")
    suffix=".exe" if os.name=="nt" else ""
    tool_c="find_education_candidates";tool_e="lookup_education_card"
    n,d,base_meta=await service(work,"installed_default",Path(sys.executable),["-m","railterms"],[
        ("get_term",{"query":"轨枕"}),("get_source",{"query":"CN-CORE-01"})])
    assert set(n)=={"search_terms","get_term","compare_terms","get_source","check_standard"}
    assert [x["status"] for x in d]==["NOT_FOUND","NO_CATALOG"]
    queries_c=[]; queries_e=[]; casekeys=[]
    for cid,zh,en in [(f"CN-CORE-{i:02d}",z,e) for i,(z,e) in enumerate(EXPECTED,1)]+[(f"CN-INFO-{i:02d}",z,e) for i,(z,e) in enumerate(INFO,1)]:
        casekeys.append((cid,zh,en,"zh"))
        queries_c.append((tool_c,{"query":"铁路术语："+zh,"rail_context":True}))
        queries_e.append((tool_e,{"query":zh}))
        if en:
            casekeys.append((cid,zh,en,"en"))
            queries_c.append((tool_c,{"query":"铁路术语："+en,"rail_context":True}))
            queries_e.append((tool_e,{"query":en}))
    n,c,cmeta=await service(work,"installed_candidate",bindir/("railterms-education-candidates"+suffix),["--stdio"],queries_c+[
        (tool_c,{"query":"铁路术语：整车运输","rail_context":True}),
        (tool_c,{"query":"欧盟铁路术语：ticket vendor","rail_context":True}),
        (tool_c,{"query":"铁路术语：—","rail_context":True})])
    assert n==[tool_c]
    n,x,xmeta=await service(work,"installed_exact",bindir/("railterms-education-cards"+suffix),["--stdio"],queries_e+[
        (tool_e,{"query":"CN-F-03"}),(tool_e,{"query":"EU-2021-782-3-5"}),
        (tool_e,{"query":"Q633423"}),(tool_e,{"query":"—"}),(tool_e,{"query":""})])
    assert n==[tool_e]
    shared=[]
    for case,cz,ez in zip(casekeys,c,x):
        cid,zh,en,language=case
        assert cz["data_commit"]==DATA_COMMIT
        cs=[i for i in cz["items"] if i["card_id"]==cid]
        es=[i for i in ez["items"] if i["card_id"]==cid]
        assert len(cs)==len(es)==1 and set(i["card_id"] for i in cz["items"])=={cid}, (cid,language,cz["status"])
        assert ez["status"]=="EDUCATION_CARD" and len(ez["items"])==1,(cid,language,ez["status"])
        a,b=cs[0],es[0]
        verify_new(a,cid,zh,en);verify_new(b,cid,zh,en)
        assert b["explanation"] and b["distinction"]
        assert all(a.get(k)==b.get(k) for k in COMMON)
        if cid.startswith("CN-INFO-"):
            assert a.get("source_context_links")==b.get("source_context_links")
            assert bool(a.get("source_context_links")) == (cid in {"CN-INFO-03","CN-INFO-04","CN-INFO-05","CN-INFO-06","CN-INFO-10"})
        same_fields(a,b)
        shared.append(len(COMMON))
    for i,cid in enumerate(("CN-F-03","EU-2021-782-3-5")):
        ca=c[len(casekeys)+i];ex=x[len(casekeys)+i]
        assert [j["card_id"] for j in ca["items"]]==[cid] and [j["card_id"] for j in ex["items"]]==[cid]
        assert ex["items"][0]["explanation"] and ex["items"][0]["distinction"]
        same_fields(ca["items"][0],ex["items"][0])
    assert x[-5]["items"][0]["en_original"]=="" and x[-5]["items"][0]["en_verification_status"]=="UNVERIFIED_OFFICIAL_ENGLISH"
    assert x[-4]["items"][0]["source_license"]=="EUR-Lex legal-document reuse"
    assert x[-3]["items"][0]["card_id"]=="Q633423" and x[-3]["items"][0]["source_license"]=="CC0-1.0"
    assert not c[-1]["items"] and c[-1]["status"] in {"NOT_FOUND","CLARIFY"}
    assert all(r["status"]=="NOT_FOUND" and not r["items"] for r in x[-2:])
    meta={"source_commit":SOURCE_COMMIT,"data_commit":DATA_COMMIT,"default":base_meta,"candidate":cmeta,
          "exact":xmeta,"total_sdk_calls":len(d)+len(c)+len(x),"new_CN_names_each_service":10,"old_core_names_each_service":14,
          "new_EN_forms_each_service":3,"old_core_EN_forms_each_service":10,"new_blank_en_cards_each_service":7,"old_core_blank_en_cards_each_service":4,
          "common_fields_each_core_case":min(shared),"old_CN_EU_match_both":2,
          "old_Wikidata_exact_match":1,"empty_or_placeholder_rejected":3,"tamper_rejections":[]}
    return meta

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--venv",type=Path,required=True)
    parser.add_argument("--workdir",type=Path,required=True,help="new empty, non-source directory; created once")
    args=parser.parse_args()
    venv=args.venv.resolve();work=args.workdir.resolve()
    assert Path(sys.prefix).resolve()==venv and Path(railterms.__file__).resolve().is_relative_to(venv)
    pkg=Path(railterms_education.__file__).resolve().parent
    assert pkg.is_relative_to(venv) and work!=venv and not work.is_relative_to(venv)
    if work.exists():
        parser.error("workdir must not exist")
    work.mkdir(parents=True)
    assert not (work/"pyproject.toml").exists() and not (work/".git").exists()
    assert len(FILES)==15
    verify(pkg/"payload")
    loader=runpy.run_path(str(pkg/"payload"/"card_demo.py"))
    allcards=loader["load_cards"]()
    assert len(allcards)==224 and len({c["card_id"] for c in allcards})==224
    results=asyncio.run(execute(work,venv,pkg))
    for resource,func,arg,delete in [
      ("KNOWLEDGE-CARDS-13-CN-INFO.md","cards","--lookup",False),
      ("candidate_navigation.py","candidates","--find",False),
      ("KNOWLEDGE-CARDS-13-CN-INFO.md","candidates","--find",True),
      ("card_demo.py","cards","--lookup",True)]:
        with tempfile.TemporaryDirectory(prefix="tamper-",dir=work) as td:
            td=Path(td);copied=td/pkg.name;shutil.copytree(pkg,copied)
            f=copied/"payload"/resource
            if delete:f.unlink()
            else:
                with f.open("ab") as h:h.write(b"\n# isolated tamper verification\n")
            env={**os.environ,"PYTHONPATH":str(td),"PYTHONDONTWRITEBYTECODE":"1"}
            inline=f"import pathlib,railterms_education; assert pathlib.Path(railterms_education.__file__).parent==pathlib.Path({str(copied)!r}); from railterms_education.cli import {func}; {func}()"
            r=subprocess.run([sys.executable,"-c",inline,arg,"CN-CORE-01"],cwd=work,env=env,capture_output=True,text=True,timeout=20)
            assert r.returncode==2 and not r.stdout and ("Missing or non-regular" if delete else "checksum mismatch") in r.stderr
            results["tamper_rejections"].append(("missing:" if delete else "tamper:")+resource)
    verify(pkg/"payload")
    results.update({"SDK":md.version("mcp"),"python":sys.version.split()[0],"base_version":md.version("railterms-mcp"),
                    "companion_version":md.version("railterms-mcp-reference"),"fixed_resources":len(FILES),"unique_cards":len(allcards)})
    (work/"aggregate.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(results,ensure_ascii=False))
if __name__=="__main__":
    main()
